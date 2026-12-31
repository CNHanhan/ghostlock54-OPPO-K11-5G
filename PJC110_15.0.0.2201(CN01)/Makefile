# GhostLock54 for OPPO K11 5G (PJC110) - 5.4.254-qgki-g0be4cd886d85
#
# 在 Linux/WSL 下用 Debian 交叉工具链即可离线编译（无需 Android NDK）:
#   make
#   -> ghostlock54-k11  (aarch64 静态 ELF, 内嵌 kernelsu-k11.ko)
#
# 产物:
#   ghostlock54-k11  最终单文件（释放内嵌 kernelsu.ko 到 /data/local/tmp/kernelsu.ko）
#   build/           中间文件
#
# 可选:
#   make KO_SRC=/path/to/kernelsu.ko   换用自编译/自制模块
#   make CROSS=aarch64-linux-gnu-      交叉工具链前缀（默认）
#   make clean

CROSS      ?= aarch64-linux-gnu-
CC         := $(CROSS)gcc
OBJCOPY    := $(CROSS)objcopy
STRIP      := $(CROSS)strip

CFLAGS     ?= -O2 -pthread -static
LDFLAGS    ?=
BIN        := ghostlock54-k11
KO         ?= kernelsu-k11.ko
KO_SRC     ?=
BLD        := build

SRCS       := $(wildcard src/*.c)
OBJS       := $(SRCS:.c=.o)
HDRS       := $(wildcard src/*.h)
BLD_KO     := $(BLD)/kernelsu.ko
BLD_KO_OBJ := $(BLD)/kernelsu_ko.o
KO_IN       = $(if $(KO_SRC),$(KO_SRC),$(KO))

.PHONY: all clean check-offsets

all: $(BIN)

$(BLD):
	@mkdir -p $(BLD)

$(BLD_KO): $(KO_IN) | $(BLD)
	@cp -f "$(KO_IN)" "$@"
	@echo "[make] embedded module: $(KO_IN) ($$(stat -c %s $@) bytes)"

$(BLD_KO_OBJ): $(BLD_KO) | $(BLD)
	@( cd $(BLD) && $(OBJCOPY) -I binary -O elf64-littleaarch64 -B aarch64 \
	    kernelsu.ko kernelsu_ko.o )
	@echo "[make] blob objects ok"

$(BIN): $(OBJS) $(BLD_KO_OBJ) $(HDRS)
	$(CC) $(CFLAGS) $(OBJS) $(BLD_KO_OBJ) -o $@ $(LDFLAGS)
	@echo "[make] built: $@ ($$(stat -c %s $@) bytes)"

%.o: %.c $(HDRS)
	$(CC) $(CFLAGS) -c $< -o $@

clean:
	rm -f $(OBJS) $(BIN) $(BLD_KO) $(BLD_KO_OBJ)
