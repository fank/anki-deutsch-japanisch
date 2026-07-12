.PHONY: all a1 a2 b1 verbs fetch-b1 clean install

all: a1 a2 b1 verbs

a1:
	python src/generate.py a1

a2:
	python src/generate.py a2

b1:
	python src/generate.py b1

verbs:
	python src/generate.py verbs

fetch-b1:
	python src/b1/fetch_b1.py

clean:
	rm -rf output/

install:
	pip install -r requirements.txt
