# Digital Farmer

Leaf disease detection with a FastAPI API and a Streamlit UI. The detector sends a leaf image to a vision model on Groq and asks it to identify a disease, estimate severity, and suggest treatment.

Hosted Streamlit app: [https://digital-farmer-2bcgdkrfhtf5kqwzj67mye.streamlit.app/](https://digital-farmer-2bcgdkrfhtf5kqwzj67mye.streamlit.app/)

## What is in this repo

Commands below are run from the repository root. There is no `Front/` directory.

| Path | Role |
| --- | --- |
| `main.py` | Streamlit UI. Upload a JPG, JPEG, or PNG and view the result. |
| `app.py` | FastAPI app. `GET /` and `POST /disease-detection-file`. |
| `utils.py` | Turns uploaded bytes into base64 and calls the detector. Used by `app.py`. |
| `Leaf Disease/main.py` | `LeafDiseaseDetector` and `DiseaseAnalysisResult`. Calls Groq. |
| `Leaf Disease/config.py` | `AppConfig.from_env()`. Not imported by the detector or the API. |
| `test_api.py` | Calls a local API at `http://localhost:8000`. |
| `requirements.txt` | Python dependencies. |
| `.env.example` | Environment variable template. Copy to `.env`. |
| `vercel.json` | Vercel build that routes requests to `app.py`. |
| `.streamlit/config.toml` | Streamlit theme and server settings. |
| `Media/brown-spot-4 (1).jpg` | Sample image used by `test_api.py`. |
| `.devcontainer/` | Dev container that starts `streamlit run main.py` on port 8501. |

The Streamlit page runs `LeafDiseaseDetector` in-process; it does not need the FastAPI service.

`GROQ_API_KEY` is required by the Streamlit app, `Leaf Disease/main.py` and `uvicorn app:app`. Streamlit reads it from `st.secrets` (`.streamlit/secrets.toml` locally, or the app's Secrets settings on Streamlit Community Cloud) and falls back to the environment.

## Setup

Python 3. The dev container image is Python 3.11.

```bash
git clone https://github.com/Aarush2099/Digital-Farmer.git
cd Digital-Farmer
python -m venv venv
```

Activate the virtual environment, then install dependencies:

```bash
# bash or zsh
source venv/bin/activate

# Windows
venv\Scripts\activate

pip install -r requirements.txt
```

Create `.env` in the repository root (it is gitignored):

```bash
cp .env.example .env
```

Set `GROQ_API_KEY` in that file. `.env.example` uses the placeholder `your_groq_api_key_here`. Get a key from [Groq](https://console.groq.com/).

`LeafDiseaseDetector` loads that key with `python-dotenv` and uses these constants from `Leaf Disease/main.py`:

- model: `qwen/qwen3.8-27b` (override with `GROQ_MODEL`)
- temperature: `0.3`
- max completion tokens: `1024`

`.env.example` also lists `MODEL_NAME`, `MODEL_TEMPERATURE`, `MAX_COMPLETION_TOKENS`, `LOG_LEVEL`, and `LOG_FILE`. Those names are read by `AppConfig.from_env()` in `Leaf Disease/config.py`. The detector and `app.py` do not import that module, so changing them does not change a running API or `python "Leaf Disease/main.py"`.

The folder name `Leaf Disease` contains a space. Quote it in every shell:

```bash
python "Leaf Disease/main.py"
```

That command checks that the key loads and prints a startup line. It does not analyze an image.

## Run

Streamlit UI, from the repository root:

```bash
streamlit run main.py
```

Open [http://localhost:8501](http://localhost:8501). Uploads are analyzed in the Streamlit process (5 MB limit).

Local API, from the repository root, with `GROQ_API_KEY` set:

```bash
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

- API: [http://localhost:8000](http://localhost:8000)
- Generated docs: [http://localhost:8000/docs](http://localhost:8000/docs)

`GET /` returns:

```json
{
  "message": "Leaf Disease Detection API",
  "version": "1.0.0",
  "endpoints": {
    "disease_detection_file": "/disease-detection-file (POST, file upload)"
  }
}
```

`POST /disease-detection-file` accepts `multipart/form-data` with a `file` field (images only, up to 5 MB). The handler passes the bytes to `utils.convert_image_to_base64_and_test`, which calls `LeafDiseaseDetector.analyze_leaf_image_base64`. The detector sends the image to Groq as a data URL with the upload's MIME type and parses a JSON object into `DiseaseAnalysisResult`.

Fields on that result:

- `disease_detected`
- `disease_name`
- `disease_type`
- `severity`
- `confidence`
- `symptoms`
- `possible_causes`
- `treatment`
- `analysis_timestamp`

The prompt asks for `disease_type` values such as `fungal`, `bacterial`, `viral`, `pest`, `nutrient deficiency`, or `healthy`. If the image is not a leaf, the prompt asks for `disease_type` of `invalid_image`. Severity values in the prompt are `mild`, `moderate`, `severe`, or `none`. These are instructions to the model, not a fixed catalog of diseases.

The Streamlit uploader allows `jpg`, `jpeg`, and `png`. `Leaf Disease/config.py` lists `.jpg`, `.jpeg`, `.png`, `.bmp`, and `.tiff`. `app.py` does not check the file type or size.

## Test the local API

Start `uvicorn` first, then:

```bash
python test_api.py
```

The script requests `GET /` and uploads `Media/brown-spot-4 (1).jpg` to `POST /disease-detection-file`. The same upload from a shell:

```bash
curl -X POST "http://localhost:8000/disease-detection-file" \
  -F "file=@Media/brown-spot-4 (1).jpg"
```

Quote the path. The file name contains a space and parentheses.

## License

MIT. See [LICENSE](LICENSE).

Repository: [https://github.com/Aarush2099/Digital-Farmer](https://github.com/Aarush2099/Digital-Farmer)
