class AppError extends Error {
    constructor(message, status) {
        super(message);
        this.name = new.target.name;
        this.status = status;
    }
}

class ValidationError extends AppError {
    constructor(message) {
        super(message, 400);
    }
}

class NotFoundError extends AppError {
    constructor(message) {
        super(message, 404);
    }
}

// Express 4 não encaminha ao handler erros de funções async; este wrapper faz isso.
const asyncHandler = (handler) => (req, res, next) =>
    Promise.resolve(handler(req, res, next)).catch(next);

function notFoundHandler(req, res) {
    res.status(404).send('Rota não encontrada');
}

// As respostas de erro são texto simples, como na API original (o contrato HTTP não muda).
// O Express reconhece o handler de erro pelos quatro parâmetros, mesmo sem usar `next`.
function errorHandler(err, req, res, next) {
    if (err instanceof AppError) {
        return res.status(err.status).send(err.message);
    }
    if (err.type === 'entity.parse.failed') {
        return res.status(400).send('JSON inválido');
    }
    if (err.expose && err.status >= 400 && err.status < 500) {
        return res.status(err.status).send(err.message);
    }
    console.error('Erro inesperado:', err.message);
    return res.status(500).send('Erro interno do servidor');
}

module.exports = { AppError, ValidationError, NotFoundError, asyncHandler, notFoundHandler, errorHandler };
