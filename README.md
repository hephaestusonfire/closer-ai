# Closer AI - AI-Powered Sales Assistant

Closer AI is an advanced multi-agent AI system designed to assist sales professionals with the SPIN selling methodology (Situation, Problem, Implication, Need-payoff). The system uses LangGraph and LangChain to orchestrate multiple specialized AI agents that can engage in realistic sales conversations, handle objections, recommend products, and guide prospects through the buying journey.

## 🚀 Features

- **Multi-Agent Architecture**: Specialized agents for different sales functions
- **SPIN Selling Implementation**: Situation, Problem, Implication, Need-payoff methodology
- **Real-time Conversation Management**: Firebase-powered state management
- **Product Recommendation Engine**: Intelligent product matching based on prospect needs
- **Objection Handling**: Advanced techniques for overcoming sales objections
- **Product Catalog Loading**: Script to load product catalogs
- **Web-based Frontend**: Interactive chat interface for engaging with the AI assistant
- **RESTful API**: FastAPI backend with comprehensive documentation

## 🏗️ Architecture

The system consists of several specialized agents working together:

1. **Master Agent (Supervisor)**: Orchestrates the overall conversation flow and delegates tasks to specialized agents
2. **Discovery Agent**: Conducts SPIN selling questioning to uncover customer needs
3. **Recommendation Agent**: Suggests relevant products based on discovered needs using Firebase product catalog
4. **Objection Handler**: Addresses and overcomes sales objections

## 📁 Project Structure

```
closer-ai/
├── agents/                    # Specialized AI agents
│   ├── discovery_agent.py     # SPIN selling questions for uncovering needs
│   ├── master_agent.py        # Conversation orchestration
│   ├── objection_handler.py   # Objection handling
│   └── recommendation_agent.py # Product recommendations with Firebase integration
├── api/                       # FastAPI web server
│   └── main.py
├── data/                      # Data files
│   ├── processed/             # Processed data outputs
│   ├── raw/                   # Raw input data
│   └── test_scenarios.json    # Test scenarios
├── frontend/                  # Web frontend
│   ├── index.html             # Chat interface
│   ├── style.css              # Styling
│   └── script.js              # Frontend functionality
├── scripts/                   # Utility scripts
│   ├── generate_test_scenarios.py
│   └── load_products.py       # Product catalog loader
├── state/                     # State management
│   ├── firebase_session_manager.py
│   └── state_machine.py
├── tests/                     # Test modules
│   ├── run_evaluation.py
│   └── test_agent.py
├── .env                       # Environment variables
├── check.py                   # Unified verification script
├── config.py                  # Configuration management
├── requirements.txt           # Python dependencies
├── setup_firebase.py          # Firebase setup
├── setup_mac.sh              # macOS setup script
└── setup_windows.bat         # Windows setup script
```

## 🛠️ Setup Instructions

### Prerequisites

- Python 3.12+
- Firebase account
- OpenAI API key

### Quick Setup

#### For macOS:
```bash
./setup_mac.sh
```

#### For Windows:
```cmd
setup_windows.bat
```

After setup, you can start both the API server and frontend:
1. Start the API: `python api/main.py`
2. Serve the frontend: `cd frontend && python -m http.server 8001`
3. Open your browser to http://localhost:8001

### Manual Setup

1. **Create Virtual Environment**:
   ```bash
   python3 -m venv closer_ai_env
   source closer_ai_env/bin/activate  # On Windows: closer_ai_env\Scripts\activate
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment**:
   Create a `.env` file with your credentials:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   FIREBASE_PROJECT_ID=your_firebase_project_id
   FIREBASE_CREDENTIALS_PATH=./serviceAccountKey.json
   MODEL_NAME=gpt-4o
   ```

4. **Set Up Firebase**:
   ```bash
   python setup_firebase.py
   ```

## ▶️ Usage

### Run the API Server
```bash
python api/main.py
```
The API server will start on http://localhost:8000

### Serve the Frontend
To serve the frontend, you can use any static file server. For example, with Python:
```bash
# From the project root directory
cd frontend
python -m http.server 8001
```

Then open your browser to http://localhost:8001

Alternatively, you can serve the frontend directly from the API server by placing the frontend files in a `static` directory.

### Load Product Catalog
```bash
python scripts/load_products.py
```

### Generate Test Scenarios
```bash
python scripts/generate_test_scenarios.py
```

### Run Tests
```bash
python tests/test_agent.py
```

### Verify Environment
```bash
python check.py
```

## 🔧 Key Scripts

- **[load_products.py](file:///Users/nandikarajvarma/Downloads/closer-ai/scripts/load_products.py)**: Loads product data from CSV files in `data/raw/` directory and uploads to Firebase
- **[generate_test_scenarios.py](file:///Users/nandikarajvarma/Downloads/closer-ai/scripts/generate_test_scenarios.py)**: Creates test scenarios for agent evaluation
- **[check.py](file:///Users/nandikarajvarma/Downloads/closer-ai/check.py)**: Comprehensive environment verification script
- **[setup_firebase.py](file:///Users/nandikarajvarma/Downloads/closer-ai/setup_firebase.py)**: Initializes Firebase collections
- **[frontend/index.html](file:///Users/nandikarajvarma/Downloads/closer-ai/frontend/index.html)**: Web-based chat interface for interacting with the AI assistant

## 📊 API Endpoints

The FastAPI backend provides the following endpoints:

- **POST /chat**: Main chat endpoint for conversation with sales agent
- **GET /session/{session_id}**: Retrieve session information by session ID
- **GET /user/{user_id}/sessions**: Get all sessions for a specific user
- **POST /reset/{session_id}**: Clear session data
- **GET /analytics/{session_id}**: Get conversation analytics for a session
- **GET /health**: Health check endpoint
- **GET /**: Root endpoint with API information
- **GET /test/scenarios**: Get all test scenarios for evaluation
- **GET /products/search**: Search products in catalog

API documentation is available at:
- http://localhost:8000/docs (Swagger UI)
- http://localhost:8000/redoc (ReDoc)

## 💻 Frontend Interface

The project includes a web-based frontend interface that allows users to interact with the AI sales assistant:

- **Interactive Chat**: Real-time conversation with the multi-agent system
- **Visual Design**: Modern, responsive UI with gradient backgrounds and smooth animations
- **Agent Stage Tracking**: Visual indication of the current conversation stage (Greeting, Discovery, etc.)
- **Real-time Feedback**: Loading indicators and error handling
- **Mobile Responsive**: Works on both desktop and mobile devices

To use the frontend:
1. Start the API server: `python api/main.py`
2. Serve the frontend files using any static file server
3. Open your browser to the frontend URL (typically http://localhost:8001)

The frontend connects to the API server at http://localhost:8000 and provides a user-friendly interface for testing the AI sales assistant.

## 🔒 Firebase Integration

The system uses Firebase for real-time conversation state management:

- **Sessions**: Track conversation states
- **Products**: Store product catalog
- **Conversations**: Maintain conversation history
- **Statistics**: Store performance metrics

## 🧪 Testing

Run the comprehensive test suite:
```bash
python tests/test_agent.py
```

Evaluate agent performance:
```bash
python tests/run_evaluation.py
```

## 📈 Development Workflow

1. **Environment Setup**: Run `check.py` to verify setup
2. **Data Processing**: Load product catalogs
3. **Agent Training**: Use processed data to train agents
4. **Testing**: Run test scenarios to evaluate performance
5. **Deployment**: Start the API server for production use

## 🛠️ Recent Fixes and Improvements

- Fixed API key handling across all agents to ensure proper OpenAI integration
- Resolved module import issues by adding proper `__init__.py` files
- Fixed .env file formatting to ensure proper loading of environment variables
- Improved error handling and logging throughout the application
- Enhanced Firebase integration in the recommendation agent
- Fixed conversation flow issues in the master agent to properly transition between stages

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

For issues and questions, please create an issue on GitHub or contact the maintainers.