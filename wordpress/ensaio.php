<?php
// Somente para uma instalação descartável e isolada do WordPress.
add_action('template_redirect', function () {
    $modo = $_GET['serie'] ?? '';
    if (!in_array($modo, ['direta','copia'], true)) return;
    header('X-LiteSpeed-Cache-Control: '.($modo==='copia'?'public,max-age=3600':'no-cache'));
    header('Cache-Control: no-store');
    header('X-Ensaio: '.bin2hex(random_bytes(8)));
    $base = esc_url(get_template_directory_uri()).'/assets/images/';
    ?><!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title><?php bloginfo('name'); ?></title><?php wp_head(); ?>
    <style>body{font:18px/1.5 system-ui;margin:auto;padding:4vw;max-width:960px}h1{font-size:clamp(28px,4vw,46px)}img{width:100%;height:clamp(210px,32vw,350px);object-fit:cover}section{display:flex;gap:16px}figure{flex:1;margin:0}section img{height:160px}</style></head>
    <body><header><?php bloginfo('name'); ?></header><main><h1>Textos e fotos para sua empresa</h1>
    <img src="<?= $base ?>typewriter.webp" alt="Máquina de escrever" fetchpriority="high">
    <p>Planejamos o conteúdo do seu site e produzimos as fotos da sua equipe.</p>
    <section><figure><img src="<?= $base ?>location.webp" alt=""><figcaption>Visita ao local</figcaption></figure>
    <figure><img src="<?= $base ?>services-subscriber-photo.webp" alt=""><figcaption>Produção de fotos</figcaption></figure></section>
    <h2>Peça um orçamento</h2><form onsubmit="return false"><label>Seu e-mail <input disabled type="email"></label>
    <button disabled>Enviar</button></form></main><?php wp_footer(); ?></body></html><?php
    exit;
}, 0);
