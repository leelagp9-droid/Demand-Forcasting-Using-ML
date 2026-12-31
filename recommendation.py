import mysql.connector
import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from collections import defaultdict

def get_db_connection():
    """Database connection function"""
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="demandecommerce_2025"
    )
    return connection

class RecommendationSystem:
    def __init__(self):
        """Initialize the recommendation system"""
        self.conn = get_db_connection()
        self.product_data = None
        self.user_item_matrix = None
        self.product_similarity = None
        self.popular_products = None
        self.frequently_bought_together = None
        
        # Load data
        self.load_data()
        
    def load_data(self):
        """Load data from database and prepare for recommendations"""
        # Load products
        products_query = "SELECT * FROM products"
        self.product_data = pd.read_sql(products_query, self.conn)
        
        # Load user views
        views_query = """
            SELECT user_id, product_id, view_count 
            FROM product_views
        """
        views_df = pd.read_sql(views_query, self.conn)
        
        # Load purchase data
        purchase_query = """
            SELECT o.user_id, oi.product_id, SUM(oi.quantity) as purchase_count
            FROM orders o
            JOIN order_items oi ON o.id = oi.order_id
            GROUP BY o.user_id, oi.product_id
        """
        purchase_df = pd.read_sql(purchase_query, self.conn)
        
        # Create user-item interaction matrix (combining views and purchases)
        if not views_df.empty:
            # Normalize view counts (views are less important than purchases)
            views_df['normalized_count'] = views_df['view_count'] / views_df['view_count'].max() * 0.5
            
            # Prepare user-item matrix for collaborative filtering
            self.user_item_matrix = views_df.pivot_table(
                index='user_id', 
                columns='product_id', 
                values='normalized_count',
                fill_value=0
            )
            
            # Add purchase data (purchases are more important than views)
            if not purchase_df.empty:
                purchase_df['normalized_count'] = purchase_df['purchase_count'] / purchase_df['purchase_count'].max() * 1.0
                purchase_matrix = purchase_df.pivot_table(
                    index='user_id', 
                    columns='product_id', 
                    values='normalized_count',
                    fill_value=0
                )
                
                # Merge views and purchases
                for user_id in purchase_matrix.index:
                    if user_id in self.user_item_matrix.index:
                        for product_id in purchase_matrix.columns:
                            if product_id in self.user_item_matrix.columns:
                                self.user_item_matrix.at[user_id, product_id] += purchase_matrix.at[user_id, product_id]
                    else:
                        # Add new users from purchase data
                        user_data = purchase_matrix.loc[user_id]
                        self.user_item_matrix = pd.concat([self.user_item_matrix, pd.DataFrame([user_data], index=[user_id])])
        
        # Calculate product similarity based on product features
        if not self.product_data.empty:
            # One-hot encode categorical features
            product_features = pd.get_dummies(self.product_data[['category']])
            
            # Calculate cosine similarity between products
            if not product_features.empty and len(product_features) > 1:
                self.product_similarity = cosine_similarity(product_features)
            
        # Calculate popular products based on view count and purchase count
        popular_query = """
            SELECT p.id, p.name, p.category, p.price, p.image_url,
                   COALESCE(SUM(pv.view_count), 0) as total_views,
                   COALESCE(SUM(oi.quantity), 0) as total_purchases
            FROM products p
            LEFT JOIN product_views pv ON p.id = pv.product_id
            LEFT JOIN order_items oi ON p.id = oi.product_id
            GROUP BY p.id
            ORDER BY (COALESCE(SUM(pv.view_count), 0) * 0.3 + COALESCE(SUM(oi.quantity), 0) * 0.7) DESC
            LIMIT 10
        """
        self.popular_products = pd.read_sql(popular_query, self.conn)
        
        # Calculate frequently bought together products
        bought_together_query = """
            SELECT oi1.product_id as product1_id, oi2.product_id as product2_id, 
                   COUNT(*) as frequency
            FROM order_items oi1
            JOIN order_items oi2 ON oi1.order_id = oi2.order_id AND oi1.product_id < oi2.product_id
            GROUP BY oi1.product_id, oi2.product_id
            HAVING COUNT(*) > 1
            ORDER BY frequency DESC
        """
        self.frequently_bought_together = pd.read_sql(bought_together_query, self.conn)
    
    def get_similar_products(self, product_id, n=5):
        """Get similar products based on product features"""
        if self.product_similarity is None or self.product_data.empty:
            return []
        
        try:
            # Find the index of the product in the dataframe
            product_idx = self.product_data[self.product_data['id'] == product_id].index
            if len(product_idx) == 0:
                return []
            
            product_idx = product_idx[0]
            
            # Get similarity scores
            similarity_scores = list(enumerate(self.product_similarity[product_idx]))
            
            # Sort by similarity score
            similarity_scores = sorted(similarity_scores, key=lambda x: x[1], reverse=True)
            
            # Get top n similar products (excluding the product itself)
            similar_products = [self.product_data.iloc[i[0]]['id'] for i in similarity_scores[1:n+1]]
            
            # Get product details
            similar_products_details = self.product_data[self.product_data['id'].isin(similar_products)]
            
            return similar_products_details.to_dict('records')
        except Exception as e:
            print(f"Error in get_similar_products: {e}")
            return []
    
    def get_user_recommendations(self, user_id, n=5):
        """Get personalized recommendations for a user based on collaborative filtering"""
        if self.user_item_matrix is None or user_id not in self.user_item_matrix.index:
            return self.get_popular_products(n)
        
        try:
            # Get user's interaction vector
            user_interactions = self.user_item_matrix.loc[user_id]
            
            # Calculate similarity with other users
            user_similarity = cosine_similarity([user_interactions], self.user_item_matrix)[0]
            
            # Create a dictionary of user similarity scores
            user_similarity_dict = dict(zip(self.user_item_matrix.index, user_similarity))
            
            # Remove the user itself
            if user_id in user_similarity_dict:
                del user_similarity_dict[user_id]
            
            # Get products that the user hasn't interacted with
            user_products = set(self.user_item_matrix.columns[user_interactions > 0])
            candidate_products = set(self.user_item_matrix.columns) - user_products
            
            # Calculate recommendation scores
            product_scores = defaultdict(float)
            for other_user, similarity in user_similarity_dict.items():
                if similarity <= 0:
                    continue
                
                other_user_interactions = self.user_item_matrix.loc[other_user]
                
                for product in candidate_products:
                    if product in self.user_item_matrix.columns:
                        product_idx = self.user_item_matrix.columns.get_loc(product)
                        interaction = other_user_interactions.iloc[product_idx]
                        if interaction > 0:
                            product_scores[product] += similarity * interaction
            
            # Sort products by score
            recommended_products = sorted(product_scores.items(), key=lambda x: x[1], reverse=True)[:n]
            recommended_product_ids = [p[0] for p in recommended_products]
            
            # Get product details
            recommended_products_details = self.product_data[self.product_data['id'].isin(recommended_product_ids)]
            
            return recommended_products_details.to_dict('records')
        except Exception as e:
            print(f"Error in get_user_recommendations: {e}")
            return self.get_popular_products(n)
    
    def get_popular_products(self, n=5):
        """Get popular products based on views and purchases"""
        if self.popular_products is None or self.popular_products.empty:
            return []
        
        return self.popular_products.head(n).to_dict('records')
    
    def get_frequently_bought_together(self, product_id, n=3):
        """Get products frequently bought together with the given product"""
        if self.frequently_bought_together is None or self.frequently_bought_together.empty:
            return []
        
        try:
            # Find products frequently bought with the given product
            product1_matches = self.frequently_bought_together[self.frequently_bought_together['product1_id'] == product_id]
            product2_matches = self.frequently_bought_together[self.frequently_bought_together['product2_id'] == product_id]
            
            # Combine results
            related_products = []
            
            for _, row in product1_matches.iterrows():
                related_products.append((row['product2_id'], row['frequency']))
                
            for _, row in product2_matches.iterrows():
                related_products.append((row['product1_id'], row['frequency']))
            
            # Sort by frequency
            related_products = sorted(related_products, key=lambda x: x[1], reverse=True)[:n]
            related_product_ids = [p[0] for p in related_products]
            
            # Get product details
            related_products_details = self.product_data[self.product_data['id'].isin(related_product_ids)]
            
            return related_products_details.to_dict('records')
        except Exception as e:
            print(f"Error in get_frequently_bought_together: {e}")
            return []
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()

# Singleton instance
_recommendation_system = None

def get_recommendation_system():
    """Get or create the recommendation system instance"""
    global _recommendation_system
    if _recommendation_system is None:
        _recommendation_system = RecommendationSystem()
    return _recommendation_system