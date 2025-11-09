#!/usr/bin/env python3
"""
Load e-commerce products from multiple CSV files into Firebase
UPDATED: Generates 10,000 products with prices in Indian Rupees (₹)
"""
import sys
import os

# Add the project root directory to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
import json
import re
from pathlib import Path
from typing import List, Dict, Any
import numpy as np
from state.firebase_session_manager import FirebaseSessionManager


class ProductLoader:
    """Load and structure product catalog - generates 10K products with INR pricing"""
    
    def __init__(self):
        print("Initializing Product Loader...")
        
        # Initialize Firebase
        try:
            self.session_manager = FirebaseSessionManager()
            self.db = self.session_manager.db
            self.products_collection = self.db.collection('products')
            print("✓ Firebase connected")
        except Exception as e:
            print(f"⚠ Firebase initialization warning: {e}")
            self.db = None
        
        # Price generation rules in INR (Indian Rupees)
        self.price_rules = {
            'shoes': (2000, 8000),
            'boot': (3000, 12000),
            'jacket': (2500, 15000),
            'coat': (3500, 20000),
            'pants': (1500, 6000),
            'shirt': (800, 4000),
            'dress': (2000, 10000),
            'bag': (1500, 8000),
            'backpack': (2000, 10000),
            'watch': (2500, 25000),
            'jewelry': (1000, 15000),
            'electronics': (5000, 50000),
            'phone': (10000, 80000),
            'laptop': (30000, 150000),
            'tablet': (15000, 60000),
            'camera': (20000, 120000),
            'furniture': (5000, 80000),
            'home': (1000, 10000),
            'outdoor': (1500, 15000),
            'sports': (1000, 12000),
            'fitness': (800, 10000),
            'toy': (500, 5000),
            'book': (200, 2000),
            'kitchen': (500, 8000),
            'appliance': (3000, 40000),
            'default': (1000, 8000)
        }
        
        # Category detection keywords
        self.category_keywords = {
            'Clothing': ['shirt', 'pants', 'dress', 'jacket', 'coat', 'sweater', 'hoodie', 'jeans', 'kurta', 'saree'],
            'Footwear': ['shoes', 'boot', 'sandal', 'sneaker', 'slipper', 'chappal'],
            'Accessories': ['bag', 'backpack', 'wallet', 'belt', 'watch', 'jewelry', 'hat', 'sunglasses'],
            'Electronics': ['phone', 'laptop', 'tablet', 'camera', 'headphone', 'speaker', 'charger', 'tv'],
            'Home & Garden': ['furniture', 'bedding', 'kitchen', 'decor', 'lamp', 'rug', 'curtain'],
            'Outdoor & Sports': ['outdoor', 'camping', 'hiking', 'bike', 'fitness', 'sports', 'gym', 'yoga'],
            'Toys & Games': ['toy', 'game', 'puzzle', 'doll', 'action figure', 'lego'],
            'Books & Media': ['book', 'ebook', 'dvd', 'cd', 'magazine'],
            'Beauty & Personal Care': ['cosmetic', 'makeup', 'perfume', 'skincare', 'grooming'],
            'Appliances': ['refrigerator', 'washing', 'microwave', 'mixer', 'grinder']
        }
        
        # Popular Indian and international brands
        self.common_brands = [
            # Indian brands
            'Titan', 'Peter England', 'Allen Solly', 'Van Heusen', 'Fabindia',
            'Bata', 'Woodland', 'Liberty', 'Puma India', 'Wildcraft',
            # International brands
            'Nike', 'Adidas', 'Apple', 'Samsung', 'Sony', 'Dell', 'HP',
            'Canon', 'Nikon', 'Timberland', 'Columbia', 'Patagonia',
            'North Face', 'Thule', 'L.L.Bean', 'REI', 'Under Armour',
            'Levi\'s', 'Zara', 'H&M', 'Decathlon'
        ]
        
        # Product name variations for augmentation
        self.name_prefixes = [
            'Premium', 'Classic', 'Modern', 'Vintage', 'Elite', 'Pro',
            'Ultimate', 'Essential', 'Deluxe', 'Standard', 'Advanced'
        ]
        
        self.name_suffixes = [
            '2024', '2025', 'Edition', 'Collection', 'Series', 'Plus',
            'Max', 'Lite', 'Pro', 'Air'
        ]
    
    def load_csv_files(self) -> pd.DataFrame:
        """Load and merge all product CSV files"""
        data_path = Path('data/raw')
        
        product_files = [
            f for f in data_path.glob('*.csv') 
            if 'product' in f.name.lower()
        ]
        
        if not product_files:
            raise FileNotFoundError("No product CSV files found in data/raw/")
        
        print(f"\nFound {len(product_files)} product CSV files:")
        for f in product_files:
            print(f"  - {f.name}")
        
        dataframes = []
        for file in product_files:
            print(f"\nLoading {file.name}...")
            try:
                df = pd.read_csv(file, encoding='utf-8')
                print(f"  ✓ Loaded {len(df)} rows")
                dataframes.append(df)
            except UnicodeDecodeError:
                df = pd.read_csv(file, encoding='latin-1')
                print(f"  ✓ Loaded {len(df)} rows (latin-1 encoding)")
                dataframes.append(df)
        
        if len(dataframes) == 1:
            merged_df = dataframes[0]
        else:
            print("\nMerging CSV files...")
            merged_df = pd.concat(dataframes, ignore_index=True, sort=False)
            initial_len = len(merged_df)
            merged_df = merged_df.drop_duplicates()
            if initial_len != len(merged_df):
                print(f"  Removed {initial_len - len(merged_df)} duplicates")
        
        print(f"\n✓ Total unique products: {len(merged_df)}")
        
        return merged_df
    
    def augment_to_target(self, df: pd.DataFrame, target_count: int = 10000) -> pd.DataFrame:
        """Augment dataset to reach target number of products"""
        current_count = len(df)
        
        print(f"\nAugmenting from {current_count} to {target_count} products...")
        
        if current_count >= target_count:
            return df.head(target_count)
        
        augmented_rows = []
        cycles_needed = (target_count // current_count) + 1
        
        for cycle in range(cycles_needed):
            for idx, row in df.iterrows():
                if len(augmented_rows) >= target_count:
                    break
                
                # Create variation of product
                name_col = 'name' if 'name' in df.columns else df.columns[0]
                original_name = str(row[name_col])
                
                # Add variations
                if cycle == 0:
                    # Keep original
                    new_row = row.copy()
                elif cycle % 2 == 0:
                    # Add prefix
                    prefix = np.random.choice(self.name_prefixes)
                    new_row = row.copy()
                    new_row[name_col] = f"{prefix} {original_name}"
                else:
                    # Add suffix
                    suffix = np.random.choice(self.name_suffixes)
                    new_row = row.copy()
                    new_row[name_col] = f"{original_name} {suffix}"
                
                augmented_rows.append(new_row)
            
            if len(augmented_rows) >= target_count:
                break
        
        augmented_df = pd.DataFrame(augmented_rows[:target_count])
        print(f"✓ Augmented to {len(augmented_df)} products")
        
        return augmented_df
    
    def detect_category(self, name: str, description: str) -> str:
        """Detect product category from name and description"""
        text = str(f"{name} {description}").lower()
        
        for category, keywords in self.category_keywords.items():
            if any(keyword in text for keyword in keywords):
                return category
        
        return 'General'
    
    def detect_brand(self, name: str, description: str) -> str:
        """Detect brand from product name or description"""
        text = str(f"{name} {description}")
        
        for brand in self.common_brands:
            if brand.lower() in text.lower():
                return brand
        
        # Check if name starts with capitalized word (likely brand)
        words = str(name).split()
        if words and len(words[0]) > 2 and words[0][0].isupper():
            return words[0]
        
        # Random brand assignment for variety
        if np.random.random() < 0.3:
            return np.random.choice(self.common_brands)
        
        return 'Generic'
    
    def generate_price(self, name: str, description: str, category: str) -> float:
        """Generate realistic price in Indian Rupees (₹)"""
        text = str(f"{name} {description}").lower()
        
        # Determine price range based on keywords
        price_range = self.price_rules['default']
        
        for keyword, range_tuple in self.price_rules.items():
            if keyword in text:
                price_range = range_tuple
                break
        
        # Base price (random within range)
        min_price, max_price = price_range
        base_price = np.random.uniform(min_price, max_price)
        
        # Adjust based on quality indicators
        quality_keywords_high = ['premium', 'deluxe', 'professional', 'pro', 'elite']
        quality_keywords_low = ['basic', 'standard', 'simple', 'essential']
        quality_keywords_mid = ['ultimate', 'advanced', 'max', 'plus']
        
        if any(word in text for word in quality_keywords_high):
            base_price *= 1.8
        elif any(word in text for word in quality_keywords_low):
            base_price *= 0.7
        elif any(word in text for word in quality_keywords_mid):
            base_price *= 1.4
        
        # Adjust based on brand recognition
        premium_brands = ['apple', 'nike', 'sony', 'samsung', 'canon']
        indian_brands = ['titan', 'wildcraft', 'decathlon']
        
        if any(brand.lower() in text for brand in premium_brands):
            base_price *= 1.5
        elif any(brand.lower() in text for brand in indian_brands):
            base_price *= 1.2
        
        # Round to realistic Indian price points
        if base_price < 100:
            return round(base_price / 10) * 10  # Round to ₹10
        elif base_price < 1000:
            return round(base_price / 50) * 50  # Round to ₹50
        elif base_price < 5000:
            return round(base_price / 100) * 100  # Round to ₹100
        else:
            return round(base_price / 500) * 500  # Round to ₹500
    
    def extract_features(self, description: str) -> List[str]:
        """Extract key features from product description"""
        if pd.isna(description):
            return []
        
        # Parse description
        desc_str = str(description)
        desc_clean = desc_str.replace("['", "").replace("']", "").replace("'", "")
        
        feature_keywords = [
            'waterproof', 'insulated', 'breathable', 'durable', 'lightweight',
            'portable', 'adjustable', 'compact', 'wireless', 'rechargeable',
            'easy', 'comfortable', 'secure', 'reliable', 'versatile',
            'washable', 'eco-friendly', 'premium', 'handcrafted', 'imported'
        ]
        
        desc_lower = desc_clean.lower()
        features = [kw for kw in feature_keywords if kw in desc_lower]
        
        # Add random popular features for variety
        if len(features) < 3:
            additional = np.random.choice(['durable', 'comfortable', 'stylish', 'modern'], 
                                         size=3-len(features), replace=False)
            features.extend(additional)
        
        return features[:5]
    
    def determine_use_cases(self, category: str, price: float) -> List[str]:
        """Determine product use cases based on category and price"""
        use_cases = []
        
        # Based on price tier (INR)
        if price < 2000:
            use_cases.append('budget_conscious')
            use_cases.append('small_team')
        elif price < 10000:
            use_cases.append('medium_team')
            use_cases.append('professional')
        else:
            use_cases.append('premium_users')
            use_cases.append('enterprise')
        
        # Based on category
        if category in ['Electronics', 'Appliances']:
            use_cases.append('tech_savvy')
        elif category in ['Outdoor & Sports', 'Fitness']:
            use_cases.append('active_lifestyle')
        
        return use_cases if use_cases else ['general']
    
    def categorize_by_price(self, price: float) -> str:
        """Categorize products by price range (INR)"""
        if price == 0:
            return 'unknown'
        elif price < 2000:
            return 'budget'
        elif price < 10000:
            return 'mid_range'
        else:
            return 'premium'
    
    def process_products(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Process and structure product data with generated prices in INR"""
        print("\nProcessing products with INR pricing...")
        
        products = []
        
        # Find name and description columns
        name_col = 'name' if 'name' in df.columns else df.columns[0]
        desc_col = 'description' if 'description' in df.columns else (
            'desc2' if 'desc2' in df.columns else df.columns[1]
        )
        
        # Convert pandas index to a list for proper checking
        df_columns_list = [str(col) for col in df.columns]
        
        # Use iterrows with enumerate to get proper integer indices
        for enum_idx, (idx, row) in enumerate(df.iterrows()):
            # Initialize idx_int at the beginning of the loop to ensure it's always bound
            idx_int = int(enum_idx)
            
            try:
                # Safely extract values from the row, handling different data types
                row_name = row.get(name_col, f"Product {idx_int}")
                # Check if desc_col exists in DataFrame columns
                desc_col_str = str(desc_col)
                row_desc = row.get(desc_col, "") if desc_col_str in df_columns_list else ""
                
                # Convert to string, handling pandas types properly
                # Handle pandas NA values by converting to string first
                row_name_str = ""  # Initialize first
                is_na = True
                try:
                    # Try to check if it's NA using string conversion to avoid pandas boolean issues
                    row_name_str = str(row_name)
                    is_na = "NaN" in row_name_str or "None" in row_name_str or row_name is None
                except:
                    is_na = True
                    
                if is_na:
                    name = f"Product {idx_int}"
                else:
                    name = row_name_str[:200]  # Limit to 200 characters
                    
                row_desc_str = ""  # Initialize first
                is_desc_na = True
                try:
                    # Try to check if it's NA using string conversion to avoid pandas boolean issues
                    row_desc_str = str(row_desc)
                    is_desc_na = "NaN" in row_desc_str or "None" in row_desc_str or row_desc is None
                except:
                    is_desc_na = True
                    
                if is_desc_na:
                    description = ""
                else:
                    description = row_desc_str[:1000]  # Limit to 1000 characters
                    
                # Clean description
                description = description.replace("['", "").replace("']", "").replace("'", "")
                
                # Detect category and brand
                category = self.detect_category(name, description)
                brand = self.detect_brand(name, description)
                
                # Generate realistic price in INR
                price = self.generate_price(name, description, category)
                
                # Generate rating (weighted random) - ensure all values are proper types
                choices = [3.5, 4.0, 4.5, 5.0]
                probabilities = [0.1, 0.3, 0.4, 0.2]
                rating_choice = np.random.choice(choices, p=probabilities)
                rating = round(float(rating_choice), 1)
                
                product = {
                    'product_id': f"prod_{idx_int}",
                    'name': name,
                    'description': description,
                    'price': round(float(price), 2),
                    'currency': 'INR',
                    'price_tier': self.categorize_by_price(float(price)),
                    'category': str(category),
                    'brand': str(brand),
                    'features': self.extract_features(str(row_desc)),
                    'rating': float(rating),
                    'in_stock': bool(np.random.random() > 0.05),  # 95% in stock
                    'suitable_for': self.determine_use_cases(str(category), float(price))
                }
                
                products.append(product)
                
                if (idx_int + 1) % 1000 == 0:
                    print(f"Processed {idx_int + 1} products...")
                    
            except Exception as e:
                print(f"Warning: Error processing row {idx_int}: {e}")
                continue
        
        print(f"\n✓ Successfully processed {len(products)} products with INR pricing")
        return products
    
    def generate_product_stats(self, products: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate product catalog statistics"""
        if not products:
            return {}
        
        df = pd.DataFrame(products)
        
        price_stats = {
            'min': float(df['price'].min()),
            'max': float(df['price'].max()),
            'avg': float(df['price'].mean()),
            'median': float(df['price'].median())
        }
        
        categories = df['category'].value_counts().to_dict()
        price_tiers = df['price_tier'].value_counts().to_dict()
        brands = df['brand'].value_counts().head(20).to_dict()
        
        stats = {
            'total_products': len(products),
            'currency': 'INR',
            'price_stats': price_stats,
            'top_categories': categories,
            'price_tiers': price_tiers,
            'top_brands': brands,
            'avg_rating': float(df['rating'].mean()),
            'in_stock_count': int(df['in_stock'].sum())
        }
        
        output_path = Path('data/processed/product_stats.json')
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(stats, f, indent=2)
        
        return stats
    
    def save_local_copy(self, products: List[Dict[str, Any]]):
        """Save local JSON copy of products"""
        output_path = Path('data/processed/products.json')
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        print(f"\n💾 Saving {len(products)} products to local file...")
        print(f"   File size will be approximately {len(products) * 0.5 / 1024:.1f} MB")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(products, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Saved local copy to {output_path}")
    
    def upload_to_firebase(self, products: List[Dict[str, Any]]):
        """Upload products to Firebase Firestore with batch optimization"""
        if not self.db:
            print("⚠ Firebase not initialized, skipping upload")
            return
        
        print("\n🔥 Uploading to Firebase...")
        print(f"⚠ Uploading {len(products):,} products will take 2-3 minutes...")
        print("   Please be patient and don't interrupt!")
        
        batch = self.db.batch()
        batch_count = 0
        total_uploaded = 0
        
        import time
        start_time = time.time()
        
        # Use smaller batch size for stability
        batch_size = 200
        
        for product in products:
            doc_ref = self.products_collection.document(product['product_id'])
            batch.set(doc_ref, product)
            batch_count += 1
            
            if batch_count >= batch_size:
                try:
                    batch.commit()
                    total_uploaded += batch_count
                    elapsed = time.time() - start_time
                    remaining = (len(products) - total_uploaded) * (elapsed / max(total_uploaded, 1))
                    print(f"  📤 Uploaded {total_uploaded:,}/{len(products):,} products... " +
                          f"ETA: {remaining/60:.1f} minutes")
                    batch = self.db.batch()
                    batch_count = 0
                except Exception as e:
                    print(f"⚠ Error uploading batch: {e}")
                    print("   Continuing with next batch...")
                    batch = self.db.batch()
                    batch_count = 0
        
        # Upload remaining products
        if batch_count > 0:
            try:
                batch.commit()
                total_uploaded += batch_count
            except Exception as e:
                print(f"⚠ Error uploading final batch: {e}")
        
        print(f"✓ Uploaded {total_uploaded:,} products to Firebase in {(time.time()-start_time)/60:.1f} minutes")
    
    def print_stats(self, stats: Dict[str, Any]):
        """Print product statistics"""
        print("\n" + "="*60)
        print("📊 Product Catalog Statistics")
        print("="*60)
        
        print(f"\nTotal Products: {stats['total_products']:,}")
        print(f"Currency: {stats['currency']}")
        print(f"In Stock: {stats['in_stock_count']:,} ({stats['in_stock_count']/stats['total_products']*100:.1f}%)")
        
        print(f"\n💰 Price Range (INR):")
        print(f"  Min: ₹{stats['price_stats']['min']:,.2f}")
        print(f"  Max: ₹{stats['price_stats']['max']:,.2f}")
        print(f"  Avg: ₹{stats['price_stats']['avg']:,.2f}")
        print(f"  Median: ₹{stats['price_stats']['median']:,.2f}")
        
        print(f"\n📊 Price Tiers:")
        for tier, count in stats['price_tiers'].items():
            print(f"  {tier}: {count:,} ({count/stats['total_products']*100:.1f}%)")
        
        print(f"\n📦 Top 5 Categories:")
        for cat, count in list(stats['top_categories'].items())[:5]:
            print(f"  {cat}: {count:,}")
        
        print(f"\n🏷️ Top 10 Brands:")
        for brand, count in list(stats['top_brands'].items())[:10]:
            print(f"  {brand}: {count:,}")
        
        print(f"\n⭐ Average Rating: {stats['avg_rating']:.2f}/5")
        
        print(f"\n📝 Sample Products:")
        try:
            with open('data/processed/products.json', 'r') as f:
                products = json.load(f)
                for i, product in enumerate(products[:3]):
                    print(f"\n  {i+1}. {product['name']}")
                    print(f"     💰 Price: ₹{product['price']:,.2f}")
                    print(f"     📦 Category: {product['category']}")
                    print(f"     🏷️ Brand: {product['brand']}")
                    print(f"     ⭐ Rating: {product['rating']}/5")
        except:
            pass


def main():
    print("=" * 60)
    print("🚀 Closer AI - Product Catalog Loader")
    print("   Generating 10,000 Products with INR Pricing")
    print("=" * 60)
    
    try:
        loader = ProductLoader()
        
        # Load CSV files
        df = loader.load_csv_files()
        
        # Augment to 10K products (changed from 20K)
        df_augmented = loader.augment_to_target(df, target_count=10000)
        
        # Process products (with INR price generation)
        products = loader.process_products(df_augmented)
        
        if not products:
            print("\n❌ No products processed. Check CSV files.")
            return
        
        # Generate statistics
        stats = loader.generate_product_stats(products)
        loader.print_stats(stats)
        
        # Save locally
        loader.save_local_copy(products)
        
        # Ask about Firebase upload
        print("\n" + "="*60)
        print("⚠ IMPORTANT: Type 'yes' (not 'y') to upload to Firebase")
        print(f"   This will upload {len(products):,} products (takes ~2-3 minutes)")
        confirm = input("\n🔥 Upload to Firebase? (yes/no): ").strip().lower()
        
        if confirm == 'yes':
            loader.upload_to_firebase(products)
            print("\n" + "="*60)
            print("✅ Products uploaded to Firebase!")
            print("="*60)
        else:
            print("\n✓ Products saved locally only")
        
        print("\n" + "=" * 60)
        print("✅ Product loading complete!")
        print("=" * 60)
        print("\nNext: python scripts/preprocess_chats.py")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
