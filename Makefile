up:
	docker-compose up -d --build

down:
	docker-compose down

l:
	docker-compose logs

dbu: down up