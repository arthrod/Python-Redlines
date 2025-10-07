# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Set the working directory in the container
WORKDIR /app

# Install .NET SDK and other dependencies
RUN apt-get update && \
    apt-get install -y wget && \
    wget https://dot.net/v1/dotnet-install.sh -O dotnet-install.sh && \
    chmod +x ./dotnet-install.sh && \
    ./dotnet-install.sh --version 8.0.100 && \
    rm dotnet-install.sh

# Add .dotnet to the PATH
ENV PATH="/root/.dotnet:$PATH"

# Copy files required for build
COPY pyproject.toml .
COPY hatch_run_build_hook.py .
COPY build_differ.py .
COPY src/python_redlines/__about__.py src/python_redlines/__about__.py
COPY csproj/ csproj/

# Install hatch
RUN pip install hatch

# Build the project (which includes running build_differ.py)
RUN hatch run default:build

# Copy the rest of the application code
COPY . .

# Expose the port the app runs on
EXPOSE 8000

# Start the API server
CMD ["hatch", "run", "api:start"]