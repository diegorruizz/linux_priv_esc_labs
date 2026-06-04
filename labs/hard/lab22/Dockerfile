FROM debian:trixie-slim

# UTF-8
ENV LANG=C.UTF-8
ENV LC_ALL=C.UTF-8

# Instalar dependencias y limpiar caché
RUN apt-get update && apt-get install --no-install-recommends -y nano vim procps file sudo binutils findutils openssl python3 python3-pip gcc-multilib libc6-dev-i386 gdb wget && rm -rf /var/lib/apt/lists/*
RUN pip3 install --break-system-packages pwntools

# Crear usuario student
RUN useradd -m -s /bin/bash student

# Instalar GEF para student
RUN wget -O /home/student/.gdbinit-gef.py https://github.com/hugsy/gef/raw/main/gef.py && \
    echo "source /home/student/.gdbinit-gef.py" >> /home/student/.gdbinit && \
    chown student:student /home/student/.gdbinit-gef.py /home/student/.gdbinit

# Copiar programa vulnerable a buffer overflow
COPY ret2win.c /opt/ret2win.c

# Compilar con opciones inseguras
RUN gcc -o /opt/ret2win /opt/ret2win.c -m32 -fno-stack-protector -no-pie -Wl,-z,relro,-z,now

# Configurar sudoers
RUN echo "student ALL=(root) NOPASSWD: /opt/ret2win" >> /etc/sudoers

# Crear la flag solo accesible como root
RUN echo "FLAG{d616969d6ca33922c7cfa679f59a9341}" > /root/flag.txt && chmod 600 /root/flag.txt

# Mejorar apariencia de la terminal
ENV TERM=xterm-256color
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /root/.bashrc