FROM debian:trixie-slim

# Instalar dependencias y limpiar caché
RUN apt-get update && apt-get install --no-install-recommends -y nano vim procps file sudo binutils findutils openssl python3 git && rm -rf /var/lib/apt/lists/*

# Crear usuario student
RUN useradd -m -s /bin/bash student

# copiar repositorio con la herramienta su-bruteforce
COPY su-bruteforce /home/student/su-bruteforce
RUN chown -R student:student /home/student/su-bruteforce

# Asignar contraseña débil a root (fácil de adivinar por fuerza bruta)
RUN echo "root:qwer1234" | chpasswd && sed -i 's|^root:[^:]*:|root:$1$ok9go3o1$tWsxeys5vR1kDDztW0FET1:|' /etc/shadow

# Crear la flag solo accesible como root
RUN echo "FLAG{9e3be82877d8e8318e70657b44e0835d}" > /root/flag.txt && chmod 600 /root/flag.txt

# Mejorar apariencia de la terminal
ENV TERM=xterm-256color
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /root/.bashrc