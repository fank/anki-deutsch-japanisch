.PHONY: all a1 a2 clean

all: a1 a2

a1:
	python src/generate.py a1

a2:
	python src/generate.py a2

clean:
	rm -rf output/

install:
	pip install -r requirements.txt
