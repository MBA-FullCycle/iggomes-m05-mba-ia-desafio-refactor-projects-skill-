const DEFAULT_PORT = 3000;

// Toda a configuração da aplicação sai daqui. Nenhum segredo tem valor literal no código.
module.exports = {
    port: Number(process.env.PORT) || DEFAULT_PORT,
    databaseFile: ':memory:',
};
