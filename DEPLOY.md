# Deployment

The local FastAPI app exposes POST /predict. The separate docs/ frontend calls the browser API on the Hugging Face Static Space using an iframe and postMessage. It does not use a server-side prediction endpoint. The model repository is https://huggingface.co/zain3333/visionduel-classifiers . The Space is https://huggingface.co/spaces/zain3333/visionduel . Verify both ONNX files exist there before enabling Pages from main /docs. For a dedicated server deployment, use a Docker-enabled account with the project Dockerfile after running fetch.py.

The Static Space was last observed with the default template. The hosted frontend and remote inference are unverified. Use the local app for testing.
