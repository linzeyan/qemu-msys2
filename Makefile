# qemu-msys2: QEMU for Windows in one zip, made of the packages of MSYS2, on Linux or on a Mac.
#
#   make build      the zip; the first time it downloads about 370 MB
#   make package    all files of a release, with the source code, about 1 GB more
#   make release    publish them

SHELL := /bin/bash

# The project that the QEMU is for. The tag starts with it.
FOR := linzeyan/vm

ZIP  := $(shell awk '{print $$2}' qemu.sha256)
NAME := $(ZIP:-windows-amd64.zip=)
TAG  := $(FOR)/$(NAME)

.DEFAULT_GOAL := help
.PHONY: help setup build lint check package release clean

help: ## Show this help
	@awk 'BEGIN {FS = ":.*?## "}; /^[a-z0-9-]+:.*?## / {printf "  \033[36m%-10s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

setup: ## Install the pre-push hook
	git config core.hooksPath .githooks

build: build/$(ZIP) ## Make the zip and compare it with qemu.sha256

build/$(ZIP): qemu.sha256 $(wildcard pack/*)
	pack/qemu.sh $@

lint: ## Formatting and static checks
	@test -z "$$(gofmt -l .)" || { gofmt -d .; exit 1; }
	go vet ./...
	for f in pack/*.sh; do bash -n "$$f" || exit; done
	@git diff --quiet HEAD && git rev-parse 'HEAD^{tree}' >"$$(git rev-parse --git-path lint-ok)" || true

check: lint build ## Everything

package: build ## Put the files of a release in build/package
	mkdir -p build/package
	rm -f build/package/*
	pack/source.sh build/package
	cp build/$(ZIP) build/package/

release: check package ## Tag the pushed commit and publish build/package
	git diff --quiet HEAD && git fetch -q origin && git diff --quiet origin/main
	git tag "$(TAG)"
	git push origin "refs/tags/$(TAG)"
	gh release create "$(TAG)" build/package/* --verify-tag --title "$(TAG)" \
		--notes "來源、授權和打包的方式：https://github.com/linzeyan/qemu-msys2#readme"

clean: ## Remove build output
	rm -rf build
