PY ?= python3
GEN = $(PY) scripts/generate.py

.PHONY: all clean install \
        ic-pt-ats ic-pt-premium ic-en-ats ic-en-premium \
        manager-pt-ats manager-pt-premium manager-en-ats manager-en-premium

all:
	$(GEN) --all

ic-pt-ats:           ; $(GEN) --track ic      --lang pt --style ats
ic-pt-premium:       ; $(GEN) --track ic      --lang pt --style premium
ic-en-ats:           ; $(GEN) --track ic      --lang en --style ats
ic-en-premium:       ; $(GEN) --track ic      --lang en --style premium
manager-pt-ats:      ; $(GEN) --track manager --lang pt --style ats
manager-pt-premium:  ; $(GEN) --track manager --lang pt --style premium
manager-en-ats:      ; $(GEN) --track manager --lang en --style ats
manager-en-premium:  ; $(GEN) --track manager --lang en --style premium

install:
	$(PY) -m pip install -e .

clean:
	rm -rf build/
