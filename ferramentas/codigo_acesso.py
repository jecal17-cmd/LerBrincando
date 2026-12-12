"""Troca o código de acesso que libera a versão completa (revisão da Google Play e testes).
Uso: python ferramentas/codigo_acesso.py LILI-XXXX-XXXX
Grava em config.js só o resumo SHA-256 de "lerbrincando:" + código (em maiúsculas); o código em si não fica no repositório."""
import hashlib, os, re, sys
cod = sys.argv[1].strip().upper()
h = hashlib.sha256(('lerbrincando:' + cod).encode()).hexdigest()
p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'config.js')
s = open(p, encoding='utf-8').read()
s, n = re.subn(r"codigoAcessoHash: '[0-9a-f]*'", "codigoAcessoHash: '%s'" % h, s)
assert n == 1, 'campo codigoAcessoHash não encontrado em config.js'
open(p, 'w', encoding='utf-8').write(s)
print('config.js atualizado. Guarde o código', cod, 'fora do repositório.')
