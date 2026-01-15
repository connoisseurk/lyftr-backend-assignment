# Makefile for Lyftr AI Backend Assignment

# Start the application in detached mode
up:
	docker-compose up -d --build

# Stop the application and remove volumes
down:
	docker-compose down -v

# View logs for the api service
logs:
	docker-compose logs -f api

# Run the automated test script
test:
	python tester.py