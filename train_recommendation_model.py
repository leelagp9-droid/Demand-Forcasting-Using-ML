#!/usr/bin/env python
"""
Script to train the recommendation model periodically.
This script can be scheduled to run daily or weekly to update the recommendation model.
"""

import time
import logging
from recommendation import RecommendationSystem

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("recommendation_training.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("recommendation_training")

def train_model():
    """Train the recommendation model with the latest data"""
    start_time = time.time()
    logger.info("Starting recommendation model training...")
    
    try:
        # Initialize the recommendation system (this loads and processes the data)
        recommendation_system = RecommendationSystem()
        
        # Log some statistics
        if recommendation_system.user_item_matrix is not None:
            logger.info(f"Processed user-item matrix with {len(recommendation_system.user_item_matrix.index)} users and {len(recommendation_system.user_item_matrix.columns)} products")
        
        if recommendation_system.product_similarity is not None:
            logger.info(f"Calculated product similarity matrix of shape {recommendation_system.product_similarity.shape}")
        
        if recommendation_system.popular_products is not None:
            logger.info(f"Identified {len(recommendation_system.popular_products)} popular products")
        
        if recommendation_system.frequently_bought_together is not None:
            logger.info(f"Processed {len(recommendation_system.frequently_bought_together)} frequently bought together product pairs")
        
        # Close the database connection
        recommendation_system.close()
        
        elapsed_time = time.time() - start_time
        logger.info(f"Recommendation model training completed in {elapsed_time:.2f} seconds")
        
        return True
    except Exception as e:
        logger.error(f"Error training recommendation model: {e}")
        return False

if __name__ == "__main__":
    train_model()