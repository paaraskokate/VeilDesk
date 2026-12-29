from studio import scan
sample = 'demo@example.org or +91 90000 00000. PAN ABCDE1234F. ID 0000 0000 0000'
assert scan(sample,'labels')['result']=='<EMAIL> or <MOBILE>. PAN <PAN>. ID <ID>'
assert scan(sample,'blocks')['result'].count('██████')==4
assert scan('a@example.org','remove')['result']==''
assert scan('No matches','labels')['result']=='No matches'
assert scan('📧 hello@example.net','labels')['result']=='📧 <EMAIL>'
assert scan('9000000000 9000000000','labels')['counts']=={'MOBILE':2}
print('6 checks passed')
