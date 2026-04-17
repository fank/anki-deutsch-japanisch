.PHONY: all a1 a2 verbs clean install

all: a1 a2 verbs

a1:
	python src/generate.py a1

a2:
	python src/generate.py a2

verbs:
	python src/generate.py verbs

clean:
	rm -rf output/

install:
	pip install -r requirements.txt
