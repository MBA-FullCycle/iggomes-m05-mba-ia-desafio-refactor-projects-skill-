// Exceções de domínio e handler central. O projeto responde erros em texto puro,
// então o handler mantém esse formato (res.status(n).send(mensagem)).
class AppError extends Error {
    constructor(message, status) {
        super(message);
        this.status = status;
    }
}
class ValidationError extends AppError { constructor(m) { super(m, 400); } }
class UnauthorizedError extends AppError { constructor(m) { super(m, 401); } }
class ForbiddenError extends AppError { constructor(m) { super(m, 403); } }
class NotFoundError extends AppError { constructor(m) { super(m, 404); } }
class DatabaseError extends AppError { constructor(m) { super(m, 500); } }

const asyncHandler = (fn) => (req, res, next) => Promise.resolve(fn(req, res, next)).catch(next);

// eslint-disable-next-line no-unused-vars
function errorHandler(err, req, res, next) {
    if (err instanceof AppError) {
        if (err.status >= 500) console.error(`Erro de infraestrutura: ${err.cause ? err.cause.message : err.message}`);
        return res.status(err.status).send(err.message);
    }
    if (err.type === 'entity.parse.failed') return res.status(400).send('Bad Request');
    console.error(`Erro inesperado: ${err.message}`);
    return res.status(500).send('Erro interno do servidor');
}

module.exports = {
    AppError,
    ValidationError,
    UnauthorizedError,
    ForbiddenError,
    NotFoundError,
    DatabaseError,
    asyncHandler,
    errorHandler,
};
