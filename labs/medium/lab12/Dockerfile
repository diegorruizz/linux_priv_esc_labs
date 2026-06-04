FROM debian:trixie-slim

# Instalar dependencias y limpiar caché
RUN apt-get update && apt-get install --no-install-recommends -y nano vim procps file sudo binutils findutils openssl python3 && rm -rf /var/lib/apt/lists/*

# Crear usuarios student1, student2 y student3
RUN useradd -m -s /bin/bash student1 && useradd -m -s /bin/bash student2 && useradd -m -s /bin/bash student3

# Activar el bit SUID en el binario env
RUN chown student2:student2 /usr/bin/env && chmod u+s /usr/bin/env

# Activar el bit SUID en el binario python3
RUN chown student3:student3 /usr/bin/python3 && chmod u+s /usr/bin/python3

# Asignar contraseña a root
RUN echo "root:n=Xmn5qD6*M7S,&t:CAfgc|e~dpP:2" | chpasswd

# Separar la contraseña de root en distintos archivos en los directorios personales de cada usuario
RUN echo "n=Xmn5qD6*M7S,&" > /home/student2/part1.txt
RUN echo "t:CAfgc|e~dpP:2" > /home/student3/part2.txt

# Dar una pista a student1 de como resolver el lab
COPY note.txt /home/student1/note.txt

# Crear la flag solo accesible como root
RUN echo "FLAG{107c48a5cad86ea5c5a1a7c8efaa238a}" > /root/flag.txt && chmod 600 /root/flag.txt

# Mejorar apariencia de la terminal
ENV TERM=xterm-256color
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student1/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student2/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /home/student3/.bashrc
RUN echo 'PS1="\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ "' >> /root/.bashrc