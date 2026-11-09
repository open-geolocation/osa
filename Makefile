.PHONY: gen test check

GENERATED := python/src/osa/models.py typescript/src/osa.d.ts

gen:
	cd python && uv run --frozen datamodel-codegen
	cd typescript && npm run --silent gen

test:
	cd python && uv run --frozen pytest
	cd typescript && npm run --silent check

check: gen
	git diff --exit-code -- $(GENERATED)
	@test -z "$$(git ls-files --others --exclude-standard -- $(GENERATED))" || { echo "Untracked generated files: commit them."; exit 1; }
	$(MAKE) test
