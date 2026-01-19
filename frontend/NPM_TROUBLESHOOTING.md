# Troubleshooting npm install

## Problema: npm install fica carregando sem instalar

### Solução 1: Verificar e configurar o registry do npm

O npm pode estar configurado para usar um proxy/registry do trabalho. Configure para usar o registry público:

```bash
# Verificar registry atual
npm config get registry

# Configurar para registry público
npm config set registry https://registry.npmjs.org/

# Verificar se mudou
npm config get registry
```

### Solução 2: Limpar cache e reinstalar

```bash
cd frontend

# Limpar cache do npm
npm cache clean --force

# Remover node_modules e package-lock.json (se necessário)
rm -rf node_modules package-lock.json

# Reinstalar
npm install
```

### Solução 3: Usar yarn como alternativa

Se o npm continuar com problemas, você pode usar yarn:

```bash
# Instalar yarn (se não tiver)
npm install -g yarn

# Usar yarn para instalar dependências
yarn install
```

### Solução 4: Verificar configurações do npm

```bash
# Ver todas as configurações
npm config list

# Verificar se há proxies configurados
npm config get proxy
npm config get https-proxy

# Se houver proxies do trabalho, remova-os:
npm config delete proxy
npm config delete https-proxy
```

### Solução 5: Usar npm com registry específico (temporário)

Se precisar manter as configurações globais, use o registry diretamente no comando:

```bash
npm install --registry=https://registry.npmjs.org/
```

### Solução 6: Verificar conectividade

```bash
# Testar se consegue acessar o registry
curl https://registry.npmjs.org/

# Ou testar um pacote específico
npm view react
```

## Comando rápido para resolver

Execute estes comandos em sequência:

```bash
cd frontend
npm config set registry https://registry.npmjs.org/
npm cache clean --force
npm install
```

## Nota sobre configurações globais vs locais

- **Configuração global**: Afeta todos os projetos (`npm config set registry ...`)
- **Configuração local**: Apenas para este projeto (criar arquivo `.npmrc` no diretório do projeto)

Se quiser manter a configuração do trabalho para outros projetos, crie um `.npmrc` local:

```bash
cd frontend
echo "registry=https://registry.npmjs.org/" > .npmrc
```
