CC       = x86_64-w64-mingw32-gcc
OBJDUMP  = x86_64-w64-mingw32-objdump
PYTHON   = python3
ZIP      = zip

CFLAGS  ?= -std=c11 -O2 -Wall -Wextra -Wpedantic
LDLIBS   = -ladvapi32 -luser32
Rc4Key  ?= TuClaveSecreta123
Key     ?= clave123
Rc4Tool  = rc4.py

NsecSource    = NSecKrnl/src/main.c
NsecDriver    = NSecKrnl/driver/NSecKrnl.sys
NsecDist      = NSecKrnl/dist
NsecTarget    = $(NsecDist)/main.exe
NsecEncrypted = $(NsecDist)/driver_cifrado.sys
NsecPackage   = $(NsecDist)/NSecKrnlPoc.zip

K7Source      = K7RKScan/src/main.c K7RKScan/src/rc4.c K7RKScan/src/driver.c
K7Header      = K7RKScan/src/K7RKScan.h
K7Driver      = K7RKScan/driver/K7RKScan.sys
K7Dist        = K7RKScan/dist
K7Target      = $(K7Dist)/main.exe
K7Encrypted   = $(K7Dist)/K7RKScan_cifrado.sys
K7Package     = $(K7Dist)/K7RKScan.zip

.DELETE_ON_ERROR:
.PHONY: all verify clean NSecKrnl K7RKScan Force

all: NSecKrnl K7RKScan

NSecKrnl: $(NsecPackage)

K7RKScan: $(K7Package)

Force:

$(NsecDist) $(K7Dist):
	mkdir -p $@

$(NsecTarget): $(NsecSource) Makefile Force | $(NsecDist)
	$(CC) $(CFLAGS) $< -o $@ $(LDLIBS)

$(NsecEncrypted): $(NsecDriver) $(Rc4Tool) Makefile Force | $(NsecDist)
	$(PYTHON) $(Rc4Tool) $< $@ "$(Rc4Key)"

$(NsecPackage): $(NsecTarget) $(NsecEncrypted)
	rm -f $@
	$(ZIP) -j $@ $^

$(K7Target): $(K7Source) $(K7Header) Makefile Force | $(K7Dist)
	$(CC) $(CFLAGS) $(K7Source) -o $@ $(LDLIBS)

$(K7Encrypted): $(K7Driver) $(Rc4Tool) Makefile Force | $(K7Dist)
	$(PYTHON) $(Rc4Tool) $< $@ "$(Key)"

$(K7Package): $(K7Target) $(K7Encrypted)
	rm -f $@
	$(ZIP) -q -j $@ $^

verify: all
	@set -e; \
	NsecTemp="$(NsecDist)/.NSecKrnl_roundtrip.sys"; \
	K7Temp="$(K7Dist)/.K7RKScan_roundtrip.sys"; \
	rm -f "$$NsecTemp" "$$K7Temp"; \
	trap 'rm -f "$$NsecTemp" "$$K7Temp"' EXIT; \
	$(PYTHON) $(Rc4Tool) "$(NsecEncrypted)" "$$NsecTemp" "$(Rc4Key)"; \
	cmp -s "$(NsecDriver)" "$$NsecTemp"; \
	$(PYTHON) $(Rc4Tool) "$(K7Encrypted)" "$$K7Temp" "$(Key)"; \
	cmp -s "$(K7Driver)" "$$K7Temp"; \
	$(ZIP) -T "$(NsecPackage)"; \
	$(ZIP) -T "$(K7Package)"; \
	$(OBJDUMP) -f "$(NsecTarget)" | grep -q "architecture: i386:x86-64"; \
	$(OBJDUMP) -f "$(NsecDriver)" | grep -q "architecture: i386:x86-64"; \
	$(OBJDUMP) -f "$(K7Target)" | grep -q "architecture: i386:x86-64"; \
	$(OBJDUMP) -f "$(K7Driver)" | grep -q "architecture: i386:x86-64"
	@printf "[+] Ambos proyectos verificados: AMD64, ZIP y round-trip RC4.\n"

clean:
	rm -rf $(NsecDist) $(K7Dist) NSecKrnl/.verify K7RKScan/.verify __pycache__
