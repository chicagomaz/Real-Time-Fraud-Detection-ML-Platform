from setuptools import setup, find_packages

setup(
    name="fraud-detection-ml-platform",
    version="1.0.0",
    description="Real-time ML Feature Store & Inference Platform for Fraud Detection",
    author="Your Name",
    author_email="your.email@example.com",
    packages=find_packages(),
    python_requires=">=3.9",
    install_requires=[
        "fastapi>=0.104.0",
        "uvicorn>=0.24.0",
        "pydantic>=2.5.0",
        "redis>=5.0.0",
        "xgboost>=2.0.0",
        "scikit-learn>=1.3.0",
        "pandas>=2.1.0",
        "numpy>=1.26.0",
        "google-cloud-bigquery>=3.13.0",
        "prometheus-client>=0.19.0",
    ],
)
