# TravelWise AI

A Streamlit-based AI travel planning application with travel expense prediction, destination recommendations, itinerary assistance, weather information, maps/places, and flight-search features.

## Project structure

```text
TravelWise_AI/
├── app.py
├── auth.py
├── ui_theme.py
├── train_models.py
├── train_landmarks.py
├── requirements.txt
├── .env.example
├── data/          # Add the project travel dataset here
├── models/        # Generated model files go here
├── assets/        # Add the carousel images used by the UI here
└── notebooks/     # Add your project notebook here, if you want to publish it
```

## Setup (Windows PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` locally and add your own API credentials. Do not upload `.env` to GitHub.

## Dataset and model files

The uploaded source files did not include the travel spreadsheet, trained model files, notebook, or UI image assets. Add the dataset at:

```text
data/Travel details dataset.xls
```

The tabular training script expects that dataset and writes generated model artifacts into `models/`:

```powershell
python train_models.py
```

Do not run this command until you have placed the expected dataset in `data/`. The `.gitignore` excludes generated model binaries by default; if your project requires pre-trained model artifacts on GitHub, decide whether they are suitable to publish and update `.gitignore` accordingly.

The UI references these image files in `assets/`:

- `carousel_bali.jpg`
- `carousel_coastal.jpg`
- `carousel_europe.jpg`
- `carousel_kyoto.jpg`
- `carousel_mysuru.jpg`

Add the original images you have permission to publish. The landmark training script additionally requires the labelled image dataset under `data/landmark_images/train/` and `data/landmark_images/test/`; that dataset was not included in the uploaded files.

## Run the application

```powershell
python -m streamlit run app.py
```

Streamlit prints the local URL, normally `http://localhost:8501`.

## API configuration

The app supports Gemini and Duffel configuration through environment variables. Keep real API keys in your local `.env` file or in your deployment platform's secrets manager. Never commit credentials.

## Security note

The packaged `auth.py` creates the users table but does not create a shared demo account with a hard-coded password. Each user should register their own account.
