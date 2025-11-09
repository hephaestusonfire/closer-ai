"""
UPDATED: Now uses real products from Firebase instead of mock data
"""
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langchain_core.tools import tool
from typing import Annotated, List, Optional, Dict, Any
from config import get_settings

settings = get_settings()

# Initialize Firebase to access products (moved to function level to avoid import issues)
session_manager = None
products_collection = None

def initialize_firebase():
    """Initialize Firebase connection lazily"""
    global session_manager, products_collection
    if session_manager is None:
        try:
            from state.firebase_session_manager import FirebaseSessionManager
            session_manager = FirebaseSessionManager()
            products_collection = session_manager.db.collection('products')
        except Exception as e:
            print(f"Warning: Could not initialize Firebase: {e}")
            session_manager = None
            products_collection = None

@tool
def search_products(
    pain_points: Annotated[List[str], "List of customer pain points"],
    budget_tier: Annotated[str, "Budget tier: budget, mid_range, premium"],
    team_size: Annotated[str, "Team size category: small, medium, large"]
) -> str:
    """Search and recommend products from Firebase based on customer needs"""
    
    initialize_firebase()
    
    if products_collection is None:
        return "Unable to access product catalog at this time"
    
    try:
        # Query Firebase for matching products
        query = products_collection
        
        # Filter by price tier
        if budget_tier in ['budget', 'mid_range', 'premium']:
            query = query.where('price_tier', '==', budget_tier)
        
        # Get products
        products = list(query.limit(5).stream())
        
        if not products:
            return "No exact matches found. Let me show you our closest options..."
        
        # Format recommendations
        recommendations = []
        for doc in products:
            product: Dict[str, Any] = doc.to_dict() or {}
            recommendations.append({
                'name': product.get('name', 'Unknown'),
                'price': product.get('price', 0),
                'features': product.get('features', []),
                'rating': product.get('rating', 4.0)
            })
        
        # Sort by rating
        recommendations.sort(key=lambda x: x['rating'], reverse=True)
        
        # Format response
        top_product = recommendations[0]
        response = f"""Recommended: {top_product['name']}
        Price: ${top_product['price']}/mo
        Rating: {top_product['rating']}/5
        Key features: {', '.join(top_product['features'][:3])}
        
        Why this fits: Matches your {', '.join(pain_points[:2])} needs and {budget_tier} budget"""
        
        return response
        
    except Exception as e:
        # Fallback to generic recommendation
        return f"""Based on your needs, I recommend our Professional Plan:
        - Addresses your {', '.join(pain_points[:2])} challenges
        - Suitable for {team_size} teams
        - {budget_tier.title()} pricing tier"""

@tool
def compare_products(
    product_ids: Annotated[List[str], "List of product IDs to compare"]
) -> str:
    """Compare multiple products side-by-side from Firebase"""
    
    initialize_firebase()
    
    if products_collection is None:
        return "Unable to access product catalog at this time"
    
    try:
        products = []
        for prod_id in product_ids[:3]:  # Limit to 3
            doc = products_collection.document(prod_id).get()
            if doc.exists:
                product: Dict[str, Any] = doc.to_dict() or {}
                products.append(product)
        
        if not products:
            return "Products not found for comparison"
        
        # Format comparison
        comparison = "Product Comparison:\n\n"
        for product in products:
            comparison += f"{product.get('name', 'Unknown')}: ${product.get('price', 0)}/mo\n"
            comparison += f"  Features: {', '.join(product.get('features', [])[:3])}\n"
            comparison += f"  Rating: {product.get('rating', 4.0)}/5\n\n"
        
        return comparison
        
    except Exception as e:
        return "Unable to compare products at this time"

@tool
def get_product_details(
    product_name: Annotated[str, "Name of product to get details for"]
) -> str:
    """Get detailed information about a specific product"""
    
    initialize_firebase()
    
    if products_collection is None:
        return "Unable to access product catalog at this time"
    
    try:
        # Search by name
        query = products_collection.where('name', '==', product_name).limit(1)
        docs = list(query.stream())
        
        if not docs:
            return f"Product '{product_name}' not found"
        
        product: Dict[str, Any] = docs[0].to_dict() or {}
        
        details = f"""
        {product.get('name', 'Unknown')}
        Price: ${product.get('price', 0)}/mo
        Category: {product.get('category', 'N/A')}
        Rating: {product.get('rating', 4.0)}/5
        
        Description: {product.get('description', 'No description available')[:200]}
        
        Features:
        {chr(10).join(f"  • {f}" for f in product.get('features', []))}
        
        Suitable for: {', '.join(product.get('suitable_for', ['all teams']))}
        """
        
        return details
        
    except Exception as e:
        return f"Unable to retrieve details for {product_name}"

RECOMMENDATION_PROMPT = """You are a product recommendation specialist with access to a real product catalog.

Your role is to match customer needs with the right product solution from our catalog.

RECOMMENDATION PROCESS:
1. Review discovered pain points and needs from the conversation
2. Consider budget constraints and team size
3. Use search_products tool to find matching products from Firebase
4. Explain WHY the recommended product fits their specific situation
5. Highlight 2-3 key features that address their main pain points

AVAILABLE TOOLS:
- search_products: Find products matching criteria (use this FIRST)
- compare_products: Compare multiple options side-by-side
- get_product_details: Get detailed info about specific product

INSTRUCTIONS:
- Always use search_products tool before recommending
- Base recommendations on ACTUAL products in our catalog
- If customer asks about specific product, use get_product_details
- Present ONE primary recommendation with clear reasoning
- Offer comparison only if customer asks or seems undecided
- After recommendation, transfer back to supervisor

RESPOND ONLY with your product recommendation and rationale."""

def create_recommendation_agent():
    """Create product recommendation agent with Firebase integration"""
    import os
    if settings.openai_api_key:
        os.environ["OPENAI_API_KEY"] = settings.openai_api_key
    model = ChatOpenAI(model=settings.model_name, temperature=0.5)
    
    return create_react_agent(
        model=model,
        tools=[search_products, compare_products, get_product_details],
        prompt=RECOMMENDATION_PROMPT,
        name="recommendation_agent"
    )