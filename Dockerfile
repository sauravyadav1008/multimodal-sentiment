FROM public.ecr.aws/lambda/python:3.10

# Set writable cache directory
ENV TRANSFORMERS_CACHE=/tmp/hf_cache
ENV HF_HOME=/tmp/hf_cache

# Install compatible versions
RUN pip install --no-cache-dir \
    "numpy<2" \
    torch==2.0.1+cpu \
    torchvision==0.15.2+cpu \
    --index-url https://download.pytorch.org/whl/cpu

RUN pip install --no-cache-dir \
    "transformers==4.35.0" \
    boto3 \
    Pillow

COPY api/lambda_handler.py ${LAMBDA_TASK_ROOT}/lambda_handler.py

CMD ["lambda_handler.lambda_handler"]