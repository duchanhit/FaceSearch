#!/bin/bash

echo "=== Face Comparison API Production Setup ==="

# Set environment variables
export FLASK_ENV=production
export FLASK_APP=wsgi.py

# Create necessary directories
echo "Creating directories..."
mkdir -p /home/ubuntu/image_repository
mkdir -p src/database

# Copy sample images if repository is empty
if [ ! "$(ls -A /home/ubuntu/image_repository)" ]; then
    echo "Copying sample images to repository..."
    if [ -d "/home/ubuntu/upload/search_images" ]; then
        cp /home/ubuntu/upload/search_images/*.jpg /home/ubuntu/image_repository/ 2>/dev/null || true
    fi
fi

# Generate embeddings for the image repository
echo "Generating embeddings..."
python generate_embeddings.py

# Test the application
echo "Testing application..."
python -c "from wsgi import application; print('Application loaded successfully')"

echo "=== Setup Complete ==="
echo "To run the application:"
echo "  export FLASK_ENV=production"
echo "  python wsgi.py"
echo ""
echo "Or with Gunicorn:"
echo "  gunicorn --bind 0.0.0.0:5000 wsgi:application"

