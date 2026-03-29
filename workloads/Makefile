CC ?= x86_64-linux-gnu-gcc
CFLAGS ?= -O2 -static -std=c11
BIN_DIR := bin

TARGETS := $(BIN_DIR)/hello $(BIN_DIR)/branchy $(BIN_DIR)/ilp_mix $(BIN_DIR)/memory_mix

all: $(BIN_DIR) $(TARGETS)

$(BIN_DIR):
	mkdir -p $(BIN_DIR)

$(BIN_DIR)/hello: hello.c
	$(CC) $(CFLAGS) $< -o $@

$(BIN_DIR)/branchy: branchy.c
	$(CC) $(CFLAGS) $< -o $@

$(BIN_DIR)/ilp_mix: ilp_mix.c
	$(CC) $(CFLAGS) $< -o $@

$(BIN_DIR)/memory_mix: memory_mix.c
	$(CC) $(CFLAGS) $< -o $@

clean:
	rm -rf $(BIN_DIR)
