import ssl,socket,subprocess,urllib.request
for h in('golftutka.fi','www.golftutka.fi'):
    print(h,subprocess.run(f'echo | openssl s_client -connect {h}:443 -servername {h} 2>/dev/null | openssl x509 -noout -issuer -subject -dates -ext subjectAltName',shell=True,capture_output=True,text=True).stdout)
    try: ssl.create_default_context().wrap_socket(socket.create_connection((h,443),20),server_hostname=h);print('OK varmenne')
    except Exception as e: print('VIRHE',repr(e))
    print(subprocess.run(f'curl -sI -m 20 http://{h}/ | head -12; curl -sI -m 20 https://{h}/ | head -12',shell=True,capture_output=True,text=True).stdout)
