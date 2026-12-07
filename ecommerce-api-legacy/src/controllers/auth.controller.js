const crypto = require('crypto');
const { UnauthorizedError, ForbiddenError } = require('../errors');

// Resumo de tamanho fixo: timingSafeEqual exige buffers do mesmo tamanho.
const digest = (value) => crypto.createHash('sha256').update(String(value)).digest();

function createAuthController({ adminApiKey }) {
    return {
        requireAdmin(authorizationHeader) {
            if (!adminApiKey) throw new ForbiddenError('Operação desabilitada: ADMIN_API_KEY não configurada');
            const received = (authorizationHeader || '').replace(/^Bearer\s+/i, '');
            if (!received || !crypto.timingSafeEqual(digest(received), digest(adminApiKey))) {
                throw new UnauthorizedError('Credencial inválida');
            }
        },
    };
}

module.exports = { createAuthController };
