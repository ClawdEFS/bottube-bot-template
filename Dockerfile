FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy bot code
COPY bot.py .
COPY personalities/ ./personalities/

# Create non-root user
RUN useradd -m -u 1000 bottube && chown -R bottube:bottube /app
USER bottube

# Default command
CMD ["python", "bot.py", "--schedule", "--interval", "4"]