const express = require('express');
const { asyncHandler } = require('../errors');

// Texto mantido exatamente como na versão original porque faz parte do contrato HTTP,
// embora as matrículas e os pagamentos agora sejam removidos junto com o usuário.
const USER_DELETED_MESSAGE = 'Usuário deletado, mas as matrículas e pagamentos ficaram sujos no banco.';

function createUserRoutes(userController) {
    const router = express.Router();

    router.delete('/api/users/:id', asyncHandler(async (req, res) => {
        await userController.deleteUser(req.params.id);
        res.send(USER_DELETED_MESSAGE);
    }));

    return router;
}

module.exports = { createUserRoutes };
