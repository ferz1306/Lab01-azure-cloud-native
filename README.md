# 🛍️ Cadastro de Produtos – Azure Application Platform

Este projeto foi desenvolvido como parte do bootcamp **Microsoft Azure Application Platform** da **Digital Innovation One (DIO)**, com o objetivo de aplicar, na prática, os principais conceitos de integração com serviços da Azure em uma aplicação cloud-native.

---

## 🚀 Sobre o Projeto

A aplicação consiste em um **cadastro de produtos** desenvolvido em **Streamlit**, integrado aos seguintes serviços da **Microsoft Azure**:

- **Azure SQL Database** → persistência dos dados dos produtos  
- **Azure Blob Storage** → armazenamento das imagens dos produtos  

A aplicação permite realizar todas as operações básicas de um CRUD (Create, Read, Update, Delete), simulando um pequeno cenário de e-commerce.

---

## ⚙️ Funcionalidades

- ✅ Cadastro de produtos com:
  - Nome
  - Descrição
  - Preço
  - Categoria
  - Imagem
- 📸 Upload de imagens para o **Azure Blob Storage**
- 🗄️ Armazenamento dos dados no **Azure SQL Database**
- 📋 Listagem dos produtos cadastrados
- ✏️ Edição de produtos existentes
- 🗑️ Exclusão de produtos
- 🔄 Atualização da lista de produtos em tempo real

---

## 🧰 Tecnologias Utilizadas

- **Python**
- **Streamlit**
- **Azure SQL Database**
- **Azure Blob Storage**
- **Pymssql**
- **Azure SDK for Python**
- **Dotenv** (variáveis de ambiente)

---

## 🏗️ Estrutura do Projeto

```text
.
├── main.py
├── requirements.txt
├── .env.example ( arquivo não é possivel enviar para o github)
├── README.md
└── images/
    ├── tela_app.png
    ├── cadastro_produto.png
    ├── lista_produtos.png
    ├── azure_sql.png
    └── blob_storage.png
