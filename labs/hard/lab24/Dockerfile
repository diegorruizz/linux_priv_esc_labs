FROM debian:trixie-slim

# Instalar dependencias y limpiar caché
RUN apt-get update && apt-get install --no-install-recommends -y nano vim procps file sudo binutils findutils openssl python3 gcc libc6-dev strace && rm -rf /var/lib/apt/lists/*

# Crear usuarios student1, student2 y student3
RUN useradd -m -s /bin/bash student1 && useradd -m -s /bin/bash student2 && useradd -m -s /bin/bash student3

# Copiar archivos necesarios
COPY stack.h /tmp/stack.h
COPY stack.c /tmp/stack.c
COPY stack_main.c /tmp/stack_main.c
COPY calculator.h /tmp/calculator.h
COPY calculator.c /tmp/calculator.c
COPY calculator_main.c /tmp/calculator_main.c

# Compilar las librerías compartidas
RUN gcc -fPIC -c /tmp/stack.c -o /tmp/stack.o
RUN gcc -shared -o /tmp/libstack.so /tmp/stack.o
RUN gcc -fPIC -c /tmp/calculator.c -o /tmp/calculator.o
RUN gcc -shared -o /tmp/libcalculator.so /tmp/calculator.o

# Copiar librerías y headers en rutas estándar y hacer que libstack.so pertenezca a student3
RUN cp /tmp/libstack.so /usr/local/lib/ && chown student3:student3 /usr/local/lib/libstack.so
RUN cp /tmp/stack.h /usr/local/include/
RUN cp /tmp/libcalculator.so /usr/local/lib/
RUN cp /tmp/calculator.h /usr/local/include/

# Asegurarse de que el linker pueda encontrar las librerías compartidas al ejecutar
RUN ldconfig

# Compilar stack_main.c usando la librería compartida y asignarle permisos SUID
RUN gcc /tmp/stack_main.c -lstack -o /opt/stack && chmod u+s /opt/stack

# Compilar calculator_main.c usando la librería compartida
RUN gcc /tmp/calculator_main.c -lcalculator -o /opt/calculator

# Limpiar archivos temporales
RUN rm -f /tmp/stack.c /tmp/stack_main.c /tmp/stack.o /tmp/libstack.so /tmp/stack.h
RUN rm -f /tmp/calculator.c /tmp/calculator_main.c /tmp/calculator.o /tmp/libcalculator.so /tmp/calculator.h

# Configurar sudoers
RUN echo "student1 ALL=(student2) NOPASSWD: /usr/bin/ls" >> /etc/sudoers
RUN echo "student2 ALL=(student3) NOPASSWD: /opt/calculator" >> /etc/sudoers
RUN echo 'Defaults:student1 env_keep += "LD_PRELOAD"' >> /etc/sudoers
RUN echo 'Defaults:student2 env_keep += "LD_LIBRARY_PATH"' >> /etc/sudoers

# Crear la flag solo accesible como root
RUN echo "FLAG{768b12c76d3f6117cb53e27402afc489}" > /root/flag.txt && chmod 600 /root/flag.txt

# Mejorar apariencia de la terminal
ENV TERM=xterm-256color
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student1/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student2/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student3/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /root/.bashrc