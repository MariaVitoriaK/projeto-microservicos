sudo docker compose up -d --build




# Para e remove os contêineres e o volume (crucial)
sudo docker compose down -v


sudo docker compose logs db


DB_CONNECTION=mysql
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=
DB_NAME=biblioteca_front
JWT_SECRET=minha_chave_super_secreta


API_PORT=3001