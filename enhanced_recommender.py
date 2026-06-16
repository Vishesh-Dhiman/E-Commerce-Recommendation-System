"""
Enhanced Recommendation System for EMobiles
Multi-factor scoring: Budget, Specs, Brand, Rating, Popularity, Similarity
"""
import json
import re
import os
from collections import defaultdict
import math

DATA_DIR = "data/"

def extract_specs(corpus):
    """Extract phone specifications from corpus string"""
    specs = {
        'ram': 0,
        'storage': 0,
        'camera': 0,
        'battery': 0,
        'processor': '',
        'display': 0,
        'refresh_rate': 0
    }
    
    corpus_lower = str(corpus).lower()
    
    # Extract RAM
    ram_match = re.search(r'(\d+)\s*(?:gb)?.*?ram', corpus_lower)
    if ram_match:
        specs['ram'] = int(ram_match.group(1))
    
    # Extract Storage
    storage_match = re.search(r'storage(\d+)\s*gb', corpus_lower)
    if storage_match:
        specs['storage'] = int(storage_match.group(1))
    
    # Extract Camera (front or rear, take maximum)
    camera_matches = re.findall(r'(\d+)\s*mp', corpus_lower)
    if camera_matches:
        specs['camera'] = max(int(c) for c in camera_matches)
    
    # Extract Battery
    battery_match = re.search(r'capacity(\d+)', corpus_lower)
    if battery_match:
        specs['battery'] = int(battery_match.group(1))
    
    # Extract Processor
    proc_match = re.search(r'processor\s*type([^p]*?)processor', corpus_lower)
    if proc_match:
        specs['processor'] = proc_match.group(1).strip()[:30]
    
    # Extract Display Size
    display_match = re.search(r'display\s*size([^r]*?)resolution', corpus_lower)
    if display_match:
        display_text = display_match.group(1)
        inch_match = re.search(r'(\d+\.?\d*)\s*inch', display_text)
        if inch_match:
            specs['display'] = float(inch_match.group(1))
    
    # Extract Refresh Rate
    refresh_match = re.search(r'(\d+)\s*hz\s*refresh', corpus_lower)
    if refresh_match:
        specs['refresh_rate'] = int(refresh_match.group(1))
    
    return specs


def extract_brand(name):
    """Extract brand from product name"""
    brands = ['Apple', 'Samsung', 'OnePlus', 'Redmi', 'Xiaomi', 'OPPO', 'Vivo', 'Moto', 
              'Realme', 'Infinix', 'Motorola', 'Honor', 'Nothing', 'HTC']
    
    for brand in brands:
        if brand.lower() in name.lower():
            return brand.lower()
    return 'other'


class EnhancedRecommender:
    def __init__(self, products_data):
        self.products = products_data
        self.product_specs = {}
        
        # Pre-process product specifications
        for p in self.products:
            pid = p['id']
            self.product_specs[pid] = {
                'specs': extract_specs(p.get('corpus', '')),
                'brand': extract_brand(p['name']),
                'name': p['name'],
                'price': self._extract_price(p['price']),
                'rating': float(p.get('ratings', 0))
            }
    
    def _extract_price(self, price_str):
        """Extract numeric price from string"""
        price_str = str(price_str).replace('₹', '').replace(',', '')
        match = re.search(r'\d+', price_str)
        return int(match.group(0)) if match else 0
    
    def calculate_budget_score(self, user_budget, product_price):
        """
        Budget Matching Score (0-30)
        Higher score if product price is within/below user budget
        """
        if product_price <= 0:
            return 0
        
        if product_price <= user_budget:
            # Within budget - perfect match
            return 30
        else:
            # Over budget - penalize proportionally
            excess_percentage = ((product_price - user_budget) / user_budget) * 100
            if excess_percentage <= 10:
                return 25  # 10% over is still decent
            elif excess_percentage <= 20:
                return 20
            elif excess_percentage <= 30:
                return 15
            else:
                return 5
    
    def calculate_specs_score(self, user_prefs, product_specs):
        """
        Specifications Matching Score (0-40)
        Compare user requirements with product specifications
        """
        score = 0
        matches = 0
        total_criteria = 0
        
        criteria = {
            'ram': {'user_key': 'ram_min', 'weight': 10},
            'storage': {'user_key': 'storage_min', 'weight': 8},
            'camera': {'user_key': 'camera_min', 'weight': 8},
            'battery': {'user_key': 'battery_min', 'weight': 8},
            'refresh_rate': {'user_key': 'refresh_rate_min', 'weight': 6}
        }
        
        for spec, info in criteria.items():
            user_min = user_prefs.get(info['user_key'], 0)
            if user_min > 0:
                total_criteria += info['weight']
                if product_specs.get(spec, 0) >= user_min:
                    score += info['weight']
                    matches += 1
        
        if total_criteria == 0:
            return 40  # No criteria specified, full score
        
        return (score / total_criteria) * 40
    
    def calculate_brand_score(self, user_brands, product_brand):
        """
        Brand Preference Score (0-10)
        User's preferred brands get bonus
        """
        if not user_brands:
            return 5  # Neutral if no preference
        
        if product_brand in [b.lower() for b in user_brands]:
            return 10
        else:
            return 2
    
    def calculate_rating_score(self, rating):
        """
        Rating Score (0-10)
        Based on product rating
        """
        if rating >= 4.7:
            return 10
        elif rating >= 4.5:
            return 9
        elif rating >= 4.3:
            return 8
        elif rating >= 4.0:
            return 7
        elif rating >= 3.5:
            return 5
        else:
            return 3
    
    def calculate_popularity_score(self, purchase_count):
        """
        Popularity Score (0-10)
        More purchases = higher score
        """
        if purchase_count >= 1000:
            return 10
        elif purchase_count >= 500:
            return 8
        elif purchase_count >= 100:
            return 6
        elif purchase_count >= 50:
            return 4
        elif purchase_count >= 10:
            return 2
        else:
            return 1
    
    def calculate_similarity_score(self, viewed_product, candidate_product):
        """
        Similarity Score (0-10)
        Higher if specs are similar to product user viewed
        """
        if not viewed_product:
            return 0
        
        viewed_specs = self.product_specs[viewed_product]['specs']
        candidate_specs = self.product_specs[candidate_product]['specs']
        
        score = 0
        checks = 0
        
        for key in ['ram', 'storage', 'camera', 'battery', 'refresh_rate']:
            v_val = viewed_specs.get(key, 0)
            c_val = candidate_specs.get(key, 0)
            if v_val > 0:
                checks += 1
                difference = abs(v_val - c_val) / max(v_val, 1)
                if difference < 0.1:  # Within 10%
                    score += 2
                elif difference < 0.25:  # Within 25%
                    score += 1.5
                elif difference < 0.5:  # Within 50%
                    score += 0.5
        
        if checks == 0:
            return 5
        
        return min(10, (score / checks) * 10)
    
    def get_recommendations(self, user_prefs, exclude_ids=None, limit=10):
        """
        Get personalized recommendations based on user preferences
        
        user_prefs format:
        {
            'budget': 30000,
            'brands': ['Samsung', 'OnePlus'],
            'ram_min': 6,
            'storage_min': 128,
            'camera_min': 50,
            'battery_min': 5000,
            'refresh_rate_min': 90,
            'viewed_product_id': 1 (for similarity)
        }
        """
        exclude = set(exclude_ids or [])
        budget = user_prefs.get('budget', 100000)
        brands = user_prefs.get('brands', [])
        
        scores = {}
        
        for product in self.products:
            pid = product['id']
            if pid in exclude:
                continue
            
            pinfo = self.product_specs[pid]
            
            # Calculate component scores
            budget_score = self.calculate_budget_score(budget, pinfo['price'])
            specs_score = self.calculate_specs_score(user_prefs, pinfo['specs'])
            brand_score = self.calculate_brand_score(brands, pinfo['brand'])
            rating_score = self.calculate_rating_score(pinfo['rating'])
            
            # Popularity - assuming purchase_count from data
            popularity_score = self.calculate_popularity_score(
                product.get('purchase_count', 0)
            )
            
            # Similarity to viewed product
            similarity_score = 0
            if user_prefs.get('viewed_product_id'):
                similarity_score = self.calculate_similarity_score(
                    user_prefs['viewed_product_id'], pid
                )
            
            # Weighted final score
            # Budget(30%) + Specs(40%) + Brand(10%) + Rating(10%) + Popularity(10%)
            final_score = (
                (budget_score / 30) * 0.30 +
                (specs_score / 40) * 0.40 +
                (brand_score / 10) * 0.10 +
                (rating_score / 10) * 0.10 +
                (popularity_score / 10) * 0.10
            ) * 100
            
            # Boost if similar to viewed product
            if similarity_score > 0:
                final_score += similarity_score * 2
            
            scores[pid] = {
                'score': final_score,
                'budget_score': budget_score,
                'specs_score': specs_score,
                'brand_score': brand_score,
                'rating_score': rating_score,
                'popularity_score': popularity_score,
                'similarity_score': similarity_score,
                'product': product
            }
        
        # Sort by final score
        ranked = sorted(scores.items(), key=lambda x: x[1]['score'], reverse=True)
        
        return [
            {
                **v['product'],
                'recommendation_score': v['score'],
                'score_breakdown': {
                    'budget': v['budget_score'],
                    'specs': v['specs_score'],
                    'brand': v['brand_score'],
                    'rating': v['rating_score'],
                    'popularity': v['popularity_score'],
                    'similarity': v['similarity_score']
                }
            }
            for k, v in ranked[:limit]
        ]
    
    def get_similar_products(self, product_id, limit=5, exclude_ids=None):
        """Get products similar to a given product"""
        if product_id not in self.product_specs:
            return []
        
        exclude = set(exclude_ids or []) | {product_id}
        ref_specs = self.product_specs[product_id]['specs']
        ref_brand = self.product_specs[product_id]['brand']
        
        scores = {}
        
        for product in self.products:
            pid = product['id']
            if pid in exclude:
                continue
            
            pinfo = self.product_specs[pid]
            
            # Specs similarity
            spec_score = 0
            for key in ['ram', 'storage', 'camera', 'battery', 'display']:
                ref_val = ref_specs.get(key, 0)
                p_val = pinfo['specs'].get(key, 0)
                if ref_val > 0:
                    diff = abs(ref_val - p_val) / max(ref_val, 1)
                    if diff < 0.15:
                        spec_score += 2
                    elif diff < 0.4:
                        spec_score += 1
            
            # Brand similarity
            brand_match = 1 if pinfo['brand'] == ref_brand else 0
            
            # Rating similarity
            ref_rating = self.product_specs[product_id]['rating']
            p_rating = pinfo['rating']
            rating_diff = abs(ref_rating - p_rating)
            rating_score = max(0, 2 - rating_diff)
            
            total_score = spec_score + brand_match * 2 + rating_score
            scores[pid] = total_score
        
        ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return [self.product_specs[pid]['name'] for pid, _ in ranked[:limit]]


def load_products_from_csv():
    """Load products from CSV dataset"""
    import pandas as pd
    
    csv_path = DATA_DIR + "recommendation_system_dataset.csv"
    df = pd.read_csv(csv_path)
    
    products = []
    for idx, row in df.iterrows():
        products.append({
            'id': idx,
            'name': row.get('name', 'Unknown'),
            'ratings': float(row.get('ratings', 0)),
            'price': row.get('price', '0'),
            'imgURL': row.get('imgURL', ''),
            'corpus': row.get('corpus', ''),
            'purchase_count': 0  # Will be updated from orders
        })
    
    return products


def initialize_recommender():
    """Initialize the recommender system with products"""
    try:
        products = load_products_from_csv()
        return EnhancedRecommender(products)
    except Exception as e:
        print(f"Error initializing recommender: {e}")
        return None


# Global recommender instance
_recommender = initialize_recommender()


def get_recommendations(user_prefs, exclude_ids=None, limit=10):
    """Public API to get recommendations"""
    if _recommender is None:
        return []
    return _recommender.get_recommendations(user_prefs, exclude_ids, limit)


def get_similar_products(product_id, limit=5):
    """Public API to get similar products"""
    if _recommender is None:
        return []
    return _recommender.get_similar_products(product_id, limit)


def search_products(query):
    """Search products by name, brand, or specs"""
    if _recommender is None:
        return []
    
    query_lower = query.lower()
    results = []
    
    for product in _recommender.products:
        if (query_lower in product['name'].lower() or
            query_lower in _recommender.product_specs[product['id']]['brand']):
            results.append(product)
    
    return results[:20]
