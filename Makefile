.DEFAULT_GOAL := help
.PHONY: help install dev build start lint

help: ## Show the available commands
	@grep -hE '^[a-z]+:.*## ' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  make %-10s %s\n", $$1, $$2}'

install: ## Install the UI dependencies
	npm --prefix ui install

dev: ## Start the UI dev server (http://localhost:3000)
	npm --prefix ui run dev

build: ## Build the UI for production
	npm --prefix ui run build

start: ## Serve the production build (run make build first)
	npm --prefix ui run start

lint: ## Lint the UI code
	npm --prefix ui run lint

test: ## Test the code
	npm --prefix ui run test
