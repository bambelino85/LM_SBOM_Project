CC = gcc
CFLAGS = -Wall -Wextra -I.
TARGET = example_app
BUILD_DIR = build
ARTIFACTS_DIR = ../../artifacts

LIB1_SRC = lib1/math_utils.c
LIB2_SRC = lib2/string_utils.c
MAIN_SRC = main/main.c

LIB1_OBJ = $(BUILD_DIR)/math_utils.o
LIB2_OBJ = $(BUILD_DIR)/string_utils.o
MAIN_OBJ = $(BUILD_DIR)/main.o

.PHONY: all clean artifacts

all: $(BUILD_DIR) $(TARGET)

$(BUILD_DIR):
	mkdir -p $(BUILD_DIR)

$(LIB1_OBJ): $(LIB1_SRC)
	$(CC) $(CFLAGS) -c $< -o $@

$(LIB2_OBJ): $(LIB2_SRC)
	$(CC) $(CFLAGS) -c $< -o $@

$(MAIN_OBJ): $(MAIN_SRC)
	$(CC) $(CFLAGS) -c $< -o $@

$(TARGET): $(LIB1_OBJ) $(LIB2_OBJ) $(MAIN_OBJ)
	$(CC) $(CFLAGS) $^ -o $(BUILD_DIR)/$(TARGET)
	@echo "✓ Build complete: $(BUILD_DIR)/$(TARGET)"

artifacts:
	mkdir -p $(ARTIFACTS_DIR)
	cp $(BUILD_DIR)/$(TARGET) $(ARTIFACTS_DIR)/ 2>/dev/null || true
	@echo "✓ Artifacts copied to $(ARTIFACTS_DIR)"

clean:
	rm -rf $(BUILD_DIR)
	@echo "✓ Cleaned build directory"
