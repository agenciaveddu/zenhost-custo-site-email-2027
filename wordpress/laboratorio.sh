#!/usr/bin/env bash
# Apenas para Linux x86-64 em máquina de testes descartável com Docker e Bash.
set -euo pipefail
test -f ensaio.php
test ! -e wordpress
test ! -e pass
curl -fsSL https://wordpress.org/wordpress-7.2.tar.gz -o wp.tar.gz
echo 'acacf7a3a824549863e0815ad0f6b2733af8e57483957d44144bf1ba0fa8fc40  wp.tar.gz' | sha256sum -c -
tar xzf wp.tar.gz
docker network create --internal zhwp31lab
docker run -d --name zhwp31lab --network zhwp31lab --memory=480m --cpus=0.75 --pids-limit 150 -v "$PWD/wordpress:/var/www/vhosts/localhost/html" litespeedtech/openlitespeed@sha256:4e3f79963d3077ad5a6c788be546532d7664dbc0ac3e1af64df89b3a00ef2799
umask 077
openssl rand -hex 24 > pass
docker run -d --name zhwp31db --network zhwp31lab --memory=420m --cpus=.5 --pids-limit 120 --tmpfs /var/lib/mysql:rw,size=230m -e MARIADB_RANDOM_ROOT_PASSWORD=1 -e MARIADB_DATABASE=lab -e MARIADB_USER=lab -e MARIADB_PASSWORD="$(cat pass)" mariadb@sha256:a106fece95d9c406df814614fb6c7922df0687a04b38810c794223e12758eca0 --innodb-buffer-pool-size=48M --skip-log-bin
umask 022
mkdir -p wordpress/wp-content/mu-plugins
cat > wordpress/wp-config.php <<PHP
<?php
define('DB_NAME','lab');
define('DB_USER','lab');
define('DB_PASSWORD','$(cat pass)');
define('DB_HOST','zhwp31db');
define('DB_CHARSET','utf8mb4');
define('DISABLE_WP_CRON',true);
define('WP_HTTP_BLOCK_EXTERNAL',true);
define('WP_DEFAULT_THEME','twentytwentyfive');
define('WP_HOME','http://127.0.0.1:18371');
define('WP_SITEURL',WP_HOME);
\$table_prefix='wp_';
require_once __DIR__.'/wp-settings.php';
PHP
cat > install.php <<'PHP'
<?php
define('WP_INSTALLING',true);
$_SERVER['HTTP_HOST']='127.0.0.1:18371';
$_SERVER['REQUEST_URI']='/';
require '/var/www/vhosts/localhost/html/wp-load.php';
require_once ABSPATH.'wp-admin/includes/upgrade.php';
if (!is_blog_installed()) wp_install('Estúdio de Comunicação','lab','lab@example.invalid',false,'',wp_generate_password(40));
echo get_bloginfo('version').' '.get_template().' '.$wpdb->db_version().PHP_EOL;
PHP

cp ensaio.php wordpress/wp-content/mu-plugins/
for n in {1..40}; do
  if docker exec zhwp31db healthcheck.sh --connect --innodb_initialized; then break; fi
  sleep 2
done
docker exec zhwp31db healthcheck.sh --connect --innodb_initialized
docker exec -i zhwp31lab php < install.php | grep twentytwentyfive
IP=$(docker inspect -f '{{range.NetworkSettings.Networks}}{{.IPAddress}}{{end}}' zhwp31lab)
for i in direta copia copia; do
  curl -fsS -H 'Host: 127.0.0.1:18371' -D - "http://$IP/?serie=$i" -o /dev/null | grep -i 'x-litespeed-cache'
done
echo "Destino interno do túnel: $IP:80"
