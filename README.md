# HealthSense Demo - AI-Powered EHR Document Generation

A comprehensive Electronic Health Record (EHR) system that generates personalized medical documents using AI, with support for multiple languages and document types.

## 🚀 Features

- **AI-Powered Content Generation**: Uses OpenAI GPT for enhanced medical content
- **AI Image Generation**: Creates custom growth charts, anatomy diagrams, and medication guides
- **Multi-Language Support**: English and Spanish document generation
- **Smart Document Types**:
  - After-Visit Summaries
  - Care Plans (Pediatric, Adult Preventive, Postoperative)
  - Smart AI-recommended documents
- **Command-Line Interface**: Easy automation and batch processing
- **Random Patient Selection**: Automated demo with different patient types
- **PDF Generation**: Professional document creation with embedded images

## 📋 Prerequisites

- Python 3.8+
- Node.js 16+
- OpenAI API Key (for AI features)
- Foxit PDF API credentials (for PDF conversion)
- DeepL API Key (for translations)

## 🛠️ Installation

### 1. Clone the Repository
```bash
git clone <your-github-repo-url>
cd HealthSense_Demo
```

### 2. Set Up Python Environment
```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install Python dependencies
pip install -r requirements.txt
```

### 3. Set Up Node.js Projects

#### API Backend (healthsense-api)
```bash
cd healthsense-api
npm install
npm run prisma:migrate
npm run prisma:generate
```

#### React Frontend (healthsenseapp)
```bash
cd ../healthsenseapp
npm install
```

### 4. Configure Environment Variables

Create `.env` files in the root directory and subdirectories:

**Root `.env`:**
```bash
OPENAI_API_KEY=your_openai_api_key_here
FOXT_CLIENT_ID=your_foxit_client_id
FOXT_CLIENT_SECRET=your_foxit_client_secret
DEEPL_API_KEY=your_deepl_api_key
```

**healthsense-api/.env:**
```bash
DATABASE_URL="file:./dev.db"
PORT=3001
```

**healthsenseapp/.env:**
```bash
VITE_API_URL=http://localhost:3001
```

## 🚀 Usage

### Quick Start
```bash
# Interactive mode
python caredoc_ehr_app.py

# Random patient selection
python caredoc_ehr_app.py --random --ai-images

# Fully automated mode
python caredoc_ehr_app.py --auto --ai-images

# Specific patient with options
python caredoc_ehr_app.py --patient 3 --doc-type care_plan --language spanish
```

### Command-Line Options
- `--auto`: Fully automated with random patient
- `--random`: Select random patient interactively
- `--patient N`: Select specific patient (1-5)
- `--doc-type`: `after_visit_summary`, `care_plan`, or `auto`
- `--language`: `english` or `spanish`
- `--ai-images`: Include AI-generated images
- `--no-ai`: Disable AI content generation

### API Server
```bash
cd healthsense-api
npm run dev
```

### Frontend Development
```bash
cd healthsenseapp
npm run dev
```

## 📁 Project Structure

```
HealthSense_Demo/
├── caredoc_ehr_app.py          # Main EHR application
├── ai_content_generator.py     # AI content generation
├── after_visit_modules.py      # Document templates
├── medical_guidelines.py       # Medical guidelines
├── smart_patient_agent.py      # AI patient analysis
├── csv/                        # Sample patient data
├── healthsense-api/           # Node.js API backend
│   ├── prisma/                # Database schema
│   └── src/                   # API source code
├── healthsenseapp/            # React frontend
│   └── src/                   # Frontend source code
└── rag_corpus/               # Medical knowledge base
```

## 🔧 Configuration

### API Keys Setup
1. **OpenAI**: Get API key from [OpenAI Platform](https://platform.openai.com/api-keys)
2. **Foxit**: Sign up at [Foxit Developer](https://developers.foxit.com/) for PDF API
3. **DeepL**: Get API key from [DeepL API](https://www.deepl.com/pro-api)

### Environment Variables
All API keys are configured via environment variables for security. The app includes fallback defaults for development.

## 🤖 AI Features

- **Content Enhancement**: GPT-powered medical content generation
- **Image Generation**: DALL-E powered medical illustrations
- **Smart Templates**: AI selects optimal document types
- **Patient Analysis**: Intelligent patient categorization

## 📊 Demo Patients

The system includes 5 demo patients representing different care scenarios:
1. **Pediatric**: Child with routine checkup needs
2. **Adult Standard**: General adult health maintenance
3. **Adult Preventive**: Adult needing preventive screenings
4. **Postoperative**: Recent surgery follow-up
5. **Complex Care**: Multiple chronic conditions

## 🏥 Document Types

### After-Visit Summary
- Patient information
- Visit details
- Clinical findings
- Treatment plan
- Follow-up instructions

### Care Plan
- Conditional templates based on patient type
- Pediatric, preventive, or postoperative sections
- Age-appropriate recommendations
- Screening schedules
- Lifestyle guidance

## 🌍 Multi-Language Support

- **English**: Primary language
- **Spanish**: Full translation support
- Automatic language detection
- Culturally appropriate content

## 🔒 Security

- API keys stored as environment variables
- No sensitive data in version control
- Secure PDF generation
- Input validation and sanitization

## 📈 Development

### Adding New Templates
1. Create template in `after_visit_modules.py`
2. Update `CareDocEHR` class methods
3. Add conditional logic in `create_conditional_template()`

### Extending AI Features
1. Modify `ai_content_generator.py`
2. Update prompts for different content types
3. Add new image generation methods

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is for demonstration purposes. Please ensure compliance with medical data regulations and API terms of service.

## ⚠️ Disclaimer

This is a demonstration system for educational purposes. It should not be used for actual patient care or medical decision-making. Always consult qualified healthcare professionals for medical advice.

## 📞 Support

For questions or issues, please create an issue in the GitHub repository.