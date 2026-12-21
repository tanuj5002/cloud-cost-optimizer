from dataclasses import dataclass
from pydantic import BaseModel
from pathlib import Path
from dotenv import load_dotenv
import os

@dataclass(forzen=True)
class Settings(BaseModel):
    llm_provider: str = "huggingface"        # huggingface | openai_compatible
    hf_api_token: str | None = None
    llm_model: str = "meta-llama/Meta-Llama-3-8B-Instruct"
    llm_temperature: float = 0.3
    llm_max_tokens: int = 3000
    llm_timeout_seconds: int = 120
    llm_max_retries: int = 3                 # schema-retry attempts per stage
    http_max_retries: int = 3                # transient HTTP retries
    openai_api_key: str | None = None
    openai_base_url: str = "https://api.openai.com/v1"
    output_dir: Path = Path("output")
    exports_dir: Path = Path("exports")
    billing_cloud: str = "auto"              # auto | aws | azure | gcp (BR-3)
    high_cost_share: float = 0.25            # high-cost service threshold
    high_impact_savings_inr: float = 1000.0  # high-impact recommendation threshold
    random_seed: int | None = None           # reproducibility for demos/tests

def load_settings(env_file : str | None = None) -> Settings:
    if(env_file):
        load_dotenv(env_file)
    else:
        load_dotenv()
    hf_api_token = os.dotenv("HF_API_TOKEN")
    openai_api_key = os.dotenv("OPENAI_API_KEY")
    random_seed = 42
    settings = Settings(hf_api_token = hf_api_token, openai_api_key = openai_api_key, random_seed=random_seed)
    return settings

