# Import Libraries
import streamlit as st
from azure.storage.blob import BlobServiceClient
import os
import pymssql
import uuid
import json

from dotenv import load_dotenv
load_dotenv()

# Inicialização do Global State
if "produtos" not in st.session_state:
    st.session_state.produtos = []


if "produto_em_edicao" not in st.session_state:
    st.session_state.produto_em_edicao = None

#CSS
st.markdown("""
<style>
.stApp {
    background-color: #FF4500;
}

</style>
""", unsafe_allow_html=True)

st.markdown(
    "<h1 class='titulo-principal'>Cadastro de Produto | E-Commerce Cloud Azure</h1>",
    unsafe_allow_html=True
)

#Cofig Blob Storage
# Configurações do Azure Storage
BlobConnectionString = os.getenv("BLOB_CONNECTION_STRING")
BlobContainerName = os.getenv("BLOB_CONTAINER_NAME")
BlobAccountName = os.getenv("BLOB_ACCOUNT_NAME")

#Config SQL Server
SQLServer = os.getenv("SQL_SERVER")
SQL_Database = os.getenv("SQL_DATABASE")
SQL_User = os.getenv("SQL_USER")
SQL_Password = os.getenv("SQL_PASSWORD")

#Formulário de Cadastro
product_name = st.text_input("Nome do Produto")
product_description = st.text_area("Descrição do Produto")
product_price = st.number_input("Preço do Produto", min_value=0.01, step=0.01)
product_category = st.selectbox("Categoria do Produto", ["Eletrônicos", "Roupas", "Casa", "Beleza", "Esportes"])
image_url = st.file_uploader("Upload da Imagem do Produto", type=["jpg", "jpeg", "png"])

#Função para enviar imagem para o Blob Storage
def upload_image_to_blob(file):
    try:
        blob_service_client = BlobServiceClient.from_connection_string(BlobConnectionString)
        container_client = blob_service_client.get_container_client(BlobContainerName)
        blob_name = f"{uuid.uuid4()}_{file.name}"
        blob_client = container_client.get_blob_client(blob_name)
        blob_client.upload_blob(file.read(), overwrite=True)
        image_url = f"https://{BlobAccountName}.blob.core.windows.net/{BlobContainerName}/{blob_name}"
        return image_url

    except Exception as e:
        st.error(f"Erro ao enviar imagem para o Blob Storage: {e}")
        return None



# Função para inserir os dados do produto no Azure SQL Server usando pymssql
def insert_product_to_sql(name, description, price, category, image_url):
    try:
        conn = pymssql.connect(server=SQLServer, user=SQL_User, password=SQL_Password, database=SQL_Database)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO Produtos (nome, descricao, preco, categoria, imagem_url) VALUES (%s, %s, %s, %s, %s)",
                       (name, description, price, category, image_url))
        conn.commit()
        cursor.close()
        conn.close()
        return True
    except Exception as e:
        st.error(f"Erro ao inserir produto no SQL Server: {e}")
        return False


# Função para listar os produtos do Azure SQL Server
def list_products_from_sql():
    try:
        conn = pymssql.connect(server=SQLServer, user=SQL_User, password=SQL_Password, database=SQL_Database)
        cursor = conn.cursor(as_dict=True)
        cursor.execute("SELECT * FROM Produtos")
        products = cursor.fetchall()
        cursor.close()
        conn.close()
        return products
    except Exception as e:
        st.error(f"Erro ao listar produtos do SQL Server: {e}")
        return []
#Função UPDATE no backend (SQL)
def update_product_in_sql(product_id, nome, descricao, preco, categoria):
    try:
        conn = pymssql.connect(
            server=SQLServer,
            user=SQL_User,
            password=SQL_Password,
            database=SQL_Database
        )
        cursor = conn.cursor()

        cursor.execute(
            """
            UPDATE dbo.Produtos
            SET nome = %s,
                descricao = %s,
                preco = %s,
                categoria = %s
            WHERE id = %s
            """,
            (nome, descricao, preco, categoria, int(product_id))
        )

        conn.commit()
        cursor.close()
        conn.close()
        return True

    except Exception as e:
        st.error(f"Erro ao editar produto: {e}")
        return False


#Criar a função de exclusão no backend
def delete_product_from_sql(product_id):
    try:
        

        conn = pymssql.connect(
            server=SQLServer,
            user=SQL_User,
            password=SQL_Password,
            database=SQL_Database
        )
        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM dbo.Produtos WHERE id = %s",
            (int(product_id),)
        )

        conn.commit()
        cursor.close()
        conn.close()

        return cursor.rowcount > 0

    except Exception as e:
        st.error(f"Erro ao excluir produto do SQL Server: {e}")
        return False

    

#Botão de Cadastro
if st.button("Cadastrar Produto"):
    image_url = upload_image_to_blob(image_url)

    if image_url:
        sucesso = insert_product_to_sql(
            product_name,
            product_description,
            product_price,
            product_category,
            image_url
        )

        if sucesso:
            st.success("Produto cadastrado com sucesso! ✅")
           


    else:
        st.error("Erro ao enviar a imagem.")


st.header("🛍️ Produtos")

if st.button("🔄 Atualizar Produtos"):
    st.session_state.produtos = list_products_from_sql()


# ===== RENDERIZAÇÃO DOS PRODUTOS (OBRIGATÓRIA) =====
produtos = st.session_state.produtos

if not produtos:
    st.info("Nenhum produto cadastrado.")
else:
    cols = st.columns(3)

    for i, produto in enumerate(produtos):
        with cols[i % 3]:
            st.markdown("<div class='produto-card'>", unsafe_allow_html=True)
            st.markdown(
            f"<div class='produto-titulo'>{produto['nome']}</div>",
            unsafe_allow_html=True
        )

            if produto.get("imagem_url"):
                st.image(produto["imagem_url"], width=250)

            st.write(produto["descricao"])
            st.markdown(f"**Preço:** R$ {produto['preco']:.2f}")
            st.markdown(f"**Categoria:** {produto['categoria']}")

            if st.button(
                f"🗑️ Excluir {produto['nome']}",
                key=f"delete_{produto['id']}"
            ):
                sucesso = delete_product_from_sql(produto["id"])

                if sucesso:
                    st.success("Produto excluído com sucesso! ✅")
                    st.session_state.produtos = list_products_from_sql()
                    st.rerun()
                else:
                    st.error("Erro ao excluir produto.")

             #Botão de Edição
            if st.button("✏️ Editar", key=f"edit_{produto['id']}"):
                st.session_state.produto_em_edicao = produto
                st.session_state.scroll_edit = True
            
             # 👇 FECHA O CARD
            st.markdown("</div>", unsafe_allow_html=True)
# ==================================================



#Formulário de Edição
# ===== FORMULÁRIO DE EDIÇÃO =====
produto = st.session_state.produto_em_edicao

if produto is not None:
    st.markdown("## ✏️ Editar Produto")


    nome_edit = st.text_input(
        "Nome",
        value=produto["nome"],
        key="edit_nome"
    )

    descricao_edit = st.text_area(
        "Descrição",
        value=produto["descricao"],
        key="edit_descricao"
    )

    preco_edit = st.number_input(
        "Preço",
        value=float(produto["preco"]),
        step=0.01,
        key="edit_preco"
    )

    categoria_edit = st.selectbox(
        "Categoria",
        ["Eletrônicos", "Roupas", "Casa", "Beleza", "Esportes"],
        index=["Eletrônicos", "Roupas", "Casa", "Beleza", "Esportes"].index(produto["categoria"]),
        key="edit_categoria"
    )

    col1, col2 = st.columns(2)

    with col1:
        if st.button("💾 Salvar Alterações"):
            sucesso = update_product_in_sql(
                produto["id"],
                nome_edit,
                descricao_edit,
                preco_edit,
                categoria_edit
            )

            if sucesso:
                st.success("Produto atualizado com sucesso! ✅")
                st.session_state.produto_em_edicao = None
                st.session_state.produtos = list_products_from_sql()
                st.rerun()

    with col2:
        if st.button("❌ Cancelar"):
            st.session_state.produto_em_edicao = None
            st.rerun()
