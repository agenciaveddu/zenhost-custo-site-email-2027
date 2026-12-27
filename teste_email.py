"""Teste de encaminhamento, IMAP e resposta. Somente loopback e dados sintéticos."""
import asyncio
import imaplib
import json
import secrets
import smtplib
from argparse import Namespace
from contextlib import AsyncExitStack, contextmanager
from email import policy
from email.message import EmailMessage
from email.parser import BytesParser

from aiosmtpd.smtp import SMTP
from proxyprotocol.reader import ProxyProtocolReader
from pymap.backend.dict import DictBackend
from pymap.imap import IMAPServer

HOST = "127.0.0.1"
A, B, C = "empresa@example.test", "copia@example.test", "origem@example.test"
ports = {}
password = secrets.token_hex(16)


def check(ok, label):
    if not ok:
        raise RuntimeError(label)


def result(response):
    check(response[0] == "OK", str(response))
    return response[1]


@contextmanager
def session(user):
    with imaplib.IMAP4(HOST, ports[user], timeout=8) as box:
        result(box.login(user, password))
        yield box


def deliver(users, raw):
    for user in users:
        with session(user) as box:
            result(box.append("INBOX", None, None, raw))


class Router:
    async def handle_DATA(self, server, session, envelope):
        # Modelo explícito de encaminhamento que preserva o original.
        routes = {A: [A, B], C: [C]}
        if len(envelope.rcpt_tos) != 1 or envelope.rcpt_tos[0] not in routes:
            return "550 Local test only"
        await asyncio.to_thread(deliver, routes[envelope.rcpt_tos[0]], envelope.content)
        return "250 OK"


def send(sender, dest, topic, parent=None):
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = sender, dest, topic
    msg["Message-ID"] = "<" + topic + "@example.test>"
    if parent:
        msg["Reply-To"], msg["In-Reply-To"] = sender, parent["Message-ID"]
    msg.set_content("Somente para teste local.")
    with smtplib.SMTP(HOST, ports["smtp"], local_hostname="localhost", timeout=8) as smtp:
        check(not smtp.send_message(msg), "Falha SMTP")
    return msg


def messages(user, folder="INBOX"):
    with session(user) as box:
        result(box.select(folder, readonly=True))
        ids = result(box.search(None, "ALL"))[0].split()
        return [BytesParser(policy=policy.default).parsebytes(
            result(box.fetch(i, "(BODY.PEEK[])"))[0][1]) for i in ids]


def counts():
    return [len(messages(A)), len(messages(B)), len(messages(B, "Arquivo"))]


def exercise():
    original = send(C, A, "entrada")
    with session(B) as client:
        result(client.create("Arquivo"))
        result(client.select("INBOX"))
        result(client.store("1", "+FLAGS", r"(\Seen)"))
    report = {"entrada_empresa_copia_arquivo": counts()}
    check(counts() == [1, 1, 0], "Entrega")
    with session(B) as second:
        result(second.select("INBOX", readonly=True))
        check(result(second.search(None, "SEEN")) == [b"1"], "Leitura")
    with session(A) as primary:
        result(primary.select("INBOX", readonly=True))
        check(result(primary.search(None, "UNSEEN")) == [b"1"], "Independência")
    report["leitura_sincronizada_na_mesma_conta"] = True
    report["original_continua_nao_lido"] = True
    copy, = messages(B)
    check(copy["Message-ID"] == original["Message-ID"] == messages(A)[0]["Message-ID"], "ID")
    with session(B) as client:
        result(client.select("INBOX"))
        result(client.copy("1", "Arquivo"))
        result(client.store("1", "+FLAGS", r"(\Deleted)"))
        result(client.expunge())
    report["apos_arquivar_empresa_copia_arquivo"] = counts()
    check(counts() == [1, 0, 1], "Arquivo")
    check(messages(B, "Arquivo")[0]["Message-ID"] == original["Message-ID"], "Arquivo errado")
    outgoing = send(A, str(copy["From"]), "resposta", copy)
    # Salvar em Enviados é uma ação separada, aqui feita pelo cliente na caixa B.
    with session(B) as client:
        result(client.create("Enviados"))
        result(client.append("Enviados", None, None, outgoing.as_bytes(policy=policy.SMTP)))
    check(messages(B, "Enviados")[0]["Message-ID"] == outgoing["Message-ID"], "Enviados")
    report["enviados_na_conta_da_copia"] = len(messages(B, "Enviados"))
    reply, = messages(C)
    check(str(reply["From"]) == str(reply["Reply-To"]) == A, "Remetente")
    check(reply["In-Reply-To"] == original["Message-ID"], "Conversa")
    report["de_e_responder_para_da_empresa"] = True
    send(C, str(reply["Reply-To"]), "retorno", reply)
    check(counts() == [2, 1, 1], "Retorno")
    report["retorno_empresa_copia_arquivo"] = counts()
    print(json.dumps(report, indent=2))


async def main():
    async with AsyncExitStack() as stack:
        async def listen(key, server):
            await stack.enter_async_context(server)
            ports[key] = server.sockets[0].getsockname()[1]

        for user in (A, B, C):
            args = Namespace(host=[HOST], port="0", tls=False, debug=False,
                             cert=None, key=None, proxy_protocol=None, passlib_cfg=None,
                             demo_data=False, demo_user=user, demo_password=password)
            backend, config = await DictBackend.init(args)
            cb = ProxyProtocolReader(config.proxy_protocol).get_callback(
                IMAPServer(backend.login, config))
            await listen(user, await asyncio.start_server(cb, HOST, 0))
        loop = asyncio.get_running_loop()
        await listen("smtp", await loop.create_server(
            lambda: SMTP(Router(), hostname="localhost"), HOST, 0))
        await asyncio.to_thread(exercise)


if __name__ == "__main__":
    asyncio.run(main())
