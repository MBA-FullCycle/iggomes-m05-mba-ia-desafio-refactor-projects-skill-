// Configuração única: tudo vem do ambiente. Padrões não secretos iguais aos originais.
module.exports = {
    port: Number(process.env.PORT) || 3000,
    dbFile: process.env.DB_FILE || ':memory:',
    // Chave de administração: sem valor padrão. Ausente, as rotas administrativas respondem 403.
    adminApiKey: process.env.ADMIN_API_KEY || null,
};
