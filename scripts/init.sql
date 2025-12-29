-- Script de inicialização do banco de dados
-- Este script é executado automaticamente quando o container é criado

-- Tabela de contas
CREATE TABLE IF NOT EXISTS contas (
    id UUID PRIMARY KEY,
    numero VARCHAR(20) UNIQUE NOT NULL,
    agencia VARCHAR(10) DEFAULT '0001',
    usuario_id UUID NOT NULL,
    saldo DECIMAL(15, 2) DEFAULT 0,
    limite_pix_diario DECIMAL(15, 2) DEFAULT 5000,
    status VARCHAR(20) DEFAULT 'ativa',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabela de chaves PIX
CREATE TABLE IF NOT EXISTS chaves_pix (
    id UUID PRIMARY KEY,
    conta_id UUID NOT NULL REFERENCES contas(id) ON DELETE CASCADE,
    valor VARCHAR(255) UNIQUE NOT NULL,
    tipo VARCHAR(20) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabela de transações
CREATE TABLE IF NOT EXISTS transacoes (
    id UUID PRIMARY KEY,
    tipo VARCHAR(20) NOT NULL,
    valor DECIMAL(15, 2) NOT NULL,
    descricao TEXT,
    status VARCHAR(20) DEFAULT 'pendente',
    conta_origem_id UUID NOT NULL,
    conta_destino_id UUID NOT NULL,
    chave_pix_destino VARCHAR(255) NOT NULL,
    tipo_chave_pix VARCHAR(20) NOT NULL,
    data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    data_efetivacao TIMESTAMP,
    transacao_original_id UUID REFERENCES transacoes(id) ON DELETE SET NULL
);

-- Índices para performance
CREATE INDEX IF NOT EXISTS idx_transacoes_conta_origem_data ON transacoes(conta_origem_id, data_criacao);
CREATE INDEX IF NOT EXISTS idx_transacoes_conta_destino_data ON transacoes(conta_destino_id, data_criacao);
CREATE INDEX IF NOT EXISTS idx_transacoes_status ON transacoes(status);
CREATE INDEX IF NOT EXISTS idx_contas_usuario ON contas(usuario_id);

-- Dados de exemplo para desenvolvimento
INSERT INTO contas (id, numero, agencia, usuario_id, saldo, limite_pix_diario, status) VALUES
    ('a1b2c3d4-e5f6-7890-abcd-ef1234567890', '12345-6', '0001', '01b2c3d4-e5f6-7890-abcd-ef1234567890', 1000.00, 5000.00, 'ativa'),
    ('b2c3d4e5-f6a7-8901-bcde-f12345678901', '65432-1', '0001', '02c3d4e5-f6a7-8901-bcde-f12345678901', 500.00, 5000.00, 'ativa')
ON CONFLICT (id) DO NOTHING;

INSERT INTO chaves_pix (id, conta_id, valor, tipo) VALUES
    ('c3d4e5f6-a7b8-9012-cdef-123456789012', 'a1b2c3d4-e5f6-7890-abcd-ef1234567890', '52998224725', 'cpf'),
    ('d4e5f6a7-b8c9-0123-def0-234567890123', 'b2c3d4e5-f6a7-8901-bcde-f12345678901', 'destino@email.com', 'email')
ON CONFLICT (id) DO NOTHING;

-- Mensagem de sucesso
DO $$
BEGIN
    RAISE NOTICE 'Banco de dados inicializado com sucesso!';
END $$;
