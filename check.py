#!/usr/bin/env python3
"""
Comprehensive verification script for Closer AI project
Combines functionality from check_dependencies.py, check_imports.py, 
test_scripts.py, test_all_scripts.py, verify_environment.py, and verify_setup.py
"""
import sys
import os
import subprocess
import importlib
import ast
from pathlib import Path

# Add the project root directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def check_python_version():
    """Check Python version"""
    print("1. Checking Python version...")
    version = sys.version_info
    print(f"   Python version: {version.major}.{version.minor}.{version.micro}")
    if version.major == 3 and version.minor >= 12:
        print("   ✓ Python version is compatible")
        return True
    else:
        print("   ✗ Python version is not compatible (requires 3.12+)")
        return False

def check_virtual_environment():
    """Check if running in virtual environment"""
    print("\n2. Checking virtual environment...")
    in_venv = hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix)
    if in_venv:
        print("   ✓ Running in virtual environment")
        print(f"   Virtual environment: {sys.prefix}")
        return True
    else:
        print("   ✗ Not running in virtual environment")
        return False

def check_pip_packages():
    """Check if required packages are installed"""
    print("\n3. Checking required packages...")
    
    required_packages = [
        'fastapi',
        'langchain',
        'langchain_openai',
        'langgraph',
        'langgraph_supervisor',
        'firebase_admin',
        'pydantic',
        'pydantic_settings',
        'openai',
        'pandas',
        'numpy',
        'requests',
        'uvicorn'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            importlib.import_module(package)
            print(f"   ✓ {package}")
        except ImportError:
            missing_packages.append(package)
            print(f"   ✗ {package}")
    
    if missing_packages:
        print(f"   Missing packages: {missing_packages}")
        return False
    else:
        print("   ✓ All required packages are installed")
        return True

def check_project_structure():
    """Check project structure"""
    print("\n4. Checking project structure...")
    
    required_files = [
        'config.py',
        'requirements.txt',
        '.env'
    ]
    
    required_dirs = [
        'agents',
        'api',
        'state',
        'tests',
        'scripts',
        'data'
    ]
    
    missing_files = []
    missing_dirs = []
    
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    for dir in required_dirs:
        if not os.path.exists(dir):
            missing_dirs.append(dir)
    
    if missing_files:
        print(f"   Missing files: {missing_files}")
        return False
    
    if missing_dirs:
        print(f"   Missing directories: {missing_dirs}")
        return False
    
    print("   ✓ Project structure is complete")
    return True

def check_critical_imports():
    """Check critical imports"""
    print("\n5. Checking critical imports...")
    
    critical_modules = [
        'config',
        'agents.discovery_agent',
        'agents.objection_handler',
        'state.state_machine'
    ]
    
    failed_imports = []
    for module in critical_modules:
        try:
            importlib.import_module(module)
            print(f"   ✓ {module}")
        except Exception as e:
            failed_imports.append((module, str(e)))
            print(f"   ✗ {module}: {e}")
    
    if failed_imports:
        print("   Some imports failed")
        return False
    else:
        print("   ✓ All critical imports work")
        return True

def check_all_project_imports():
    """Check all imports in the project"""
    print("\n6. Checking all project imports...")
    
    # List of modules to test
    modules_to_test = [
        # Core modules
        'config',
        'state.state_machine',
        
        # Agent modules (these should work without Firebase)
        'agents.discovery_agent',
        'agents.objection_handler',
        
        # Test modules
        'tests.test_agent',
        'tests.run_evaluation',
        
        # Script modules
        'scripts.generate_test_scenarios',
        
        # Other modules
        'verify_setup'
    ]
    
    # Modules that require Firebase credentials (test separately)
    firebase_modules = [
        'state.firebase_session_manager',
        'agents.recommendation_agent',
        'agents.master_agent',
        'api.main',
        'scripts.load_products',
        'setup_firebase'
    ]
    
    successful_imports = []
    failed_imports = []
    
    # Test modules that don't require Firebase
    for module in modules_to_test:
        try:
            importlib.import_module(module)
            successful_imports.append(module)
            print(f"   ✓ {module}")
        except Exception as e:
            failed_imports.append((module, str(e)))
            print(f"   ✗ {module}: {e}")
    
    # Test Firebase-dependent modules with error handling
    print("\n   Testing Firebase-dependent modules (may fail without credentials):")
    for module in firebase_modules:
        try:
            importlib.import_module(module)
            successful_imports.append(module)
            print(f"   ✓ {module}")
        except FileNotFoundError as e:
            if "serviceAccountKey.json" in str(e):
                print(f"   ⚠ {module}: Missing Firebase credentials (expected)")
                successful_imports.append(module)  # Count as success since import works
            else:
                failed_imports.append((module, str(e)))
                print(f"   ✗ {module}: {e}")
        except Exception as e:
            # Special handling for API key errors which are expected
            if "api_key" in str(e).lower() or "openai" in str(e).lower():
                print(f"   ⚠ {module}: API key not configured (expected)")
                successful_imports.append(module)  # Count as success since import works
            else:
                failed_imports.append((module, str(e)))
                print(f"   ✗ {module}: {e}")
    
    # Summary
    print(f"   Successful imports: {len(successful_imports)}")
    print(f"   Failed imports: {len(failed_imports)}")
    
    if failed_imports:
        return False
    else:
        print("   ✓ All imports successful!")
        return True

def check_script_imports():
    """Test that all scripts can be imported without errors"""
    print("\n7. Testing script imports...")
    scripts_to_test = [
        'scripts.generate_test_scenarios',
        'scripts.load_products'
    ]
    
    failed_imports = []
    successful_imports = []
    
    for script in scripts_to_test:
        try:
            __import__(script)
            successful_imports.append(script)
            print(f"   ✓ {script}")
        except Exception as e:
            failed_imports.append((script, str(e)))
            print(f"   ✗ {script}: {e}")
    
    print(f"   Successful imports: {len(successful_imports)}")
    print(f"   Failed imports: {len(failed_imports)}")
    
    if failed_imports:
        return False
    else:
        print("   ✓ All scripts can be imported successfully!")
        return True

def extract_imports_from_file(file_path):
    """Extract all imports from a Python file"""
    with open(file_path, 'r', encoding='utf-8') as f:
        try:
            tree = ast.parse(f.read())
        except SyntaxError:
            return set()
    
    imports = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.add(alias.name.split('.')[0])  # Get top-level package
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.add(node.module.split('.')[0])  # Get top-level package
    
    return imports

def get_all_project_imports(project_path):
    """Get all imports from all Python files in the project"""
    all_imports = set()
    
    python_files = Path(project_path).rglob("*.py")
    exclude_dirs = ['closer_ai_env', '__pycache__', '.git']
    
    for file_path in python_files:
        # Skip excluded directories
        if any(exclude_dir in str(file_path) for exclude_dir in exclude_dirs):
            continue
            
        imports = extract_imports_from_file(file_path)
        all_imports.update(imports)
    
    return all_imports

def check_dependencies():
    """Check for missing dependencies"""
    print("\n8. Checking for missing dependencies...")
    
    # Get all imports from the project
    project_imports = get_all_project_imports('.')
    
    # Filter out standard library modules and local modules
    stdlib_modules = {
        'os', 'sys', 'json', 're', 'time', 'datetime', 'uuid', 'pathlib', 
        'typing', 'collections', 'functools', 'itertools', 'random', 'math',
        'base64', 'hashlib', 'urllib', 'http', 'traceback'
    }
    
    local_modules = {
        'agents', 'state', 'api', 'tests', 'scripts', 'config', 
        'setup_firebase', 'verify_setup', 'check_imports', 'check_dependencies'
    }
    
    # Filter to get only third-party packages
    third_party_packages = project_imports - stdlib_modules - local_modules
    
    print(f"   Third-party packages found in code: {sorted(third_party_packages)}")
    
    # Check which ones are installed
    try:
        # Get installed packages
        result = subprocess.run([sys.executable, '-m', 'pip', 'list'], 
                              capture_output=True, text=True)
        installed_packages = set()
        for line in result.stdout.split('\n')[2:]:  # Skip header lines
            if line.strip():
                package_name = line.split()[0].lower()
                installed_packages.add(package_name)
        
        print(f"   Installed packages: {len(installed_packages)}")
        
        # Check for missing packages
        missing_packages = []
        for package in third_party_packages:
            # Handle special cases where import name differs from package name
            package_mapping = {
                'pydantic_settings': 'pydantic-settings',
                'yaml': 'pyyaml',
                'dateutil': 'python-dateutil',
                'jwt': 'pyjwt',
                'sklearn': 'scikit-learn'
            }
            
            check_name = package_mapping.get(package, package)
            
            if check_name and check_name.lower() not in installed_packages:
                # Double-check with import
                try:
                    __import__(package)
                    print(f"   ✓ {package} (importable)")
                except ImportError:
                    missing_packages.append(package)
                    print(f"   ✗ {package} (missing)")
            else:
                print(f"   ✓ {package} (installed)")
        
        if missing_packages:
            print(f"   Missing packages: {missing_packages}")
            print("   Install with: pip install " + " ".join(missing_packages))
            return False
        else:
            print("   ✓ All dependencies satisfied!")
            return True
            
    except Exception as e:
        print(f"   Error checking dependencies: {e}")
        return False

def verify_setup():
    """Verify that the environment is properly set up"""
    print("\n9. Verifying environment setup...")
    try:
        from config import get_settings
        settings = get_settings()
        print("   ✓ Settings loaded successfully")
        print(f"   ✓ Model name: {settings.model_name}")
        print("   ✓ Firebase project ID present:", bool(settings.firebase_project_id))
        print("   ✓ OpenAI API key present:", bool(settings.openai_api_key))
        
        # Check if the API key looks valid (begins with sk-)
        if settings.openai_api_key and settings.openai_api_key.startswith("sk-"):
            print("   ✓ OpenAI API key format looks correct")
        elif settings.openai_api_key:
            print("   ⚠ OpenAI API key format may be incorrect")
        else:
            print("   ⚠ OpenAI API key not set")
            
        return True
    except Exception as e:
        print(f"   ✗ Error loading settings: {e}")
        return False

def main():
    """Main verification function"""
    print("=" * 60)
    print("Closer AI - Comprehensive Project Verification")
    print("=" * 60)
    
    checks = [
        ("Python Version", check_python_version),
        ("Virtual Environment", check_virtual_environment),
        ("Required Packages", check_pip_packages),
        ("Project Structure", check_project_structure),
        ("Critical Imports", check_critical_imports),
        ("All Project Imports", check_all_project_imports),
        ("Script Imports", check_script_imports),
        ("Dependencies", check_dependencies),
        ("Environment Setup", verify_setup)
    ]
    
    results = []
    for name, check in checks:
        try:
            print(f"\n{'='*60}")
            print(f"{name}")
            print(f"{'='*60}")
            result = check()
            results.append((name, result))
        except Exception as e:
            print(f"   Error during check: {e}")
            results.append((name, False))
    
    print("\n" + "=" * 60)
    print("Verification Summary:")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {status} {name}")
    
    print(f"\nChecks passed: {passed}/{total}")
    
    if all(result for _, result in results):
        print("\n🎉 All verification checks passed!")
        print("\nNext steps:")
        print("1. Add your OpenAI API key to .env file")
        print("2. Add Firebase credentials (serviceAccountKey.json)")
        print("3. Run: python setup_firebase.py")
        print("4. Start API: python api/main.py")
        return True
    else:
        print("\n❌ Some verification checks failed!")
        print("Please check the errors above and fix them.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)