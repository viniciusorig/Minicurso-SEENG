drop table if exists venda;
drop table if exists estoque;
drop table if exists clientes;
drop table if exists produto;

create table if not exists clientes(
        nome varchar(100) not null, 
        email varchar(100) not null,
        telefone varchar(13) not null,
        cpf varchar(11) not null primary key
        );

create table if not exists produto(
        id serial primary key not null,
        preco numeric(5, 2) not null,
        vencimento date not null,
        nome varchar(10) not null,
        fornecedor varchar(100) not null
      );

create table if not exists estoque(
      entrada timestamp not null default NOW(),
      endereco varchar(500) not null,
      produto_id int references produto(id) not null,
      quantidade numeric(5,2) not null
      );

create table if not exists venda(
  produto_id int references produto(id) not null,
  data_venda timestamp default NOW() not null,
  qtd_produto numeric(5,2) not null,
  cliente_id varchar(11) references clientes(cpf) not null,
  numero_nota int default random() not null
);
