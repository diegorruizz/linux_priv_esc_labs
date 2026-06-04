FROM debian:trixie-slim

# Instalar dependencias y limpiar caché
RUN apt-get update && apt-get install --no-install-recommends -y nano vim procps file sudo binutils findutils openssl python3 && rm -rf /var/lib/apt/lists/*

# Crear usuario student
RUN useradd -m -s /bin/bash student

# Asignar contraseña a root
RUN echo "root:Bwz4#=D)rwpsX0,]Ht@m!~fFi,TCpnN," | chpasswd

# Exponer la contraseña de root como variable de entorno
ENV DB_PASSWORD=Bwz4#=D)rwpsX0,]Ht@m!~fFi,TCpnN,

# Crear la flag solo accesible como root
RUN echo "FLAG{612af2ca96e7764a5d9c26bbe4bd56fb}" > /root/flag.txt && chmod 600 /root/flag.txt

# Mejorar apariencia de la terminal
ENV TERM=xterm-256color
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /root/.bashrc