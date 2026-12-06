.PHONY: all a1 a2 b1 b2 verbs lid praeteritum fetch-b1 select-b2 merge-b2 fetch-lid clean install

all: a1 a2 b1 b2 verbs lid praeteritum

a1:
	python src/generate.py a1

a2:
	python src/generate.py a2

b1:
	python src/generate.py b1

b2:
	python src/generate.py b2

verbs:
	python src/generate.py verbs

lid:
	python src/generate.py lid

praeteritum:
	python src/generate.py praeteritum

fetch-b1:
	python src/b1/fetch_b1.py

select-b2:
	python src/b2/select_b2.py

merge-b2:
	python src/b2/merge_b2.py

fetch-lid:
	python src/lid/fetch_lid.py

clean:
	rm -rf output/

install:
	pip install -r requirements.txt
