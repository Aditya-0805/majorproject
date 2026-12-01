
# FREELANZO AI Service

An independent AI microservice for matching freelance projects
with suitable freelancers using semantic similarity.

## Features

- Semantic matching with Sentence Transformers
- Freelancer ranking using match, rating, and experience scores
- FastAPI REST endpoints
- API-key authentication
- Input validation
- Interactive API documentation

## Technology Stack

- Python
- FastAPI
- Sentence Transformers
- NumPy
- Uvicorn

## Project Structure

    freelanzo-ai-service/
    ├── main.py
    ├── matching.py
    ├── auth.py
    ├── requirements.txt
    ├── README.md
    └── .gitignore

## Requirements

- Python 3.11 or newer
- Git
- Internet access for the initial AI model download

## Installation

Clone the repository:

    git clone https://github.com/AnujD2506/freelanzo-ai-service.git
    cd freelanzo-ai-service

Create a virtual environment:

Windows PowerShell:

    py -m venv .venv
    .venv\Scripts\Activate.ps1

Git Bash:

    py -m venv .venv
    source .venv/Scripts/activate

Install dependencies:

    python -m pip install -r requirements.txt

## Configure the API Key

Generate a long, random API key and set it as an environment
variable before starting the service.

Git Bash:

    export AI_API_KEY="replace-with-your-own-long-random-secret"

PowerShell:

    $env:AI_API_KEY="replace-with-your-own-long-random-secret"

Never commit real API keys to GitHub.

## Run the Service

    uvicorn main:app --reload

The service runs locally at:

    http://127.0.0.1:8000

Interactive API documentation:

    http://127.0.0.1:8000/docs

Health endpoint:

    http://127.0.0.1:8000/health

## API Endpoints

### GET /health

Checks whether the service is running.

### POST /rank-freelancers

Ranks freelancers against a project.

Required request header:

    X-API-Key: YOUR_API_KEY

Example request body:

    {
      "project": {
        "id": "project-101",
        "title": "Build a React dashboard",
        "description": "Create a responsive dashboard with charts and API integration.",
        "required_skills": ["React", "JavaScript", "REST API"],
        "budget": 500
      },
      "freelancers": [
        {
          "id": "freelancer-101",
          "bio": "Full-stack developer who builds React applications.",
          "skills": ["React", "JavaScript", "Node.js"],
          "portfolio": ["Built an analytics dashboard"],
          "experience": ["Developed web applications"],
          "years_of_experience": 3,
          "average_rating": 4.6
        },
        {
          "id": "freelancer-102",
          "bio": "Python developer with machine learning experience.",
          "skills": ["Python", "FastAPI", "Machine Learning"],
          "portfolio": ["Built an ML prediction API"],
          "experience": ["Developed Python backend services"],
          "years_of_experience": 2,
          "average_rating": 4.2
        }
      ],
      "top_k": 10
    }

The response contains a ranked list of freelancer IDs,
match scores, component scores, and the model version.

## Scoring

- Semantic project match: 70%
- Freelancer rating: 20%
- Years of experience: 10%

These are initial heuristic weights and should be evaluated
against real outcomes before production use.

Scores are ranking signals, not probabilities of successful
project completion. The client retains the final hiring decision.

## Integration with FREELANZO

The main application should call this API from its server-side
code. Send only the freelancer and project information needed
for matching.

Configure these environment variables in the main application:

    AI_SERVICE_URL=https://your-deployed-service.example
    AI_API_KEY=your-shared-secret

Send the API key through the X-API-Key request header.

Do not expose the API key in browser-side code or NEXT_PUBLIC
environment variables.

## Security and Privacy

- Keep API keys secret.
- Use HTTPS in deployment.
- Validate and minimize the data sent to the service.
- Do not send passwords, authentication tokens, or private
  financial information to the ranking endpoint.
- Review ranking outcomes for bias before production use.

## License

Add the license appropriate for your project.
