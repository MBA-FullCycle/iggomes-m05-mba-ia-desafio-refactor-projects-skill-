const express = require('express');
const { asyncHandler } = require('../errors');

function createUserRoutes({ authController, userController }) {
    const router = express.Router();
    router.delete('/api/users/:id', asyncHandler(async (req, res) => {
        authController.requireAdmin(req.get('Authorization'));
        res.send(await userController.deleteUser(req.params.id));
    }));
    return router;
}

module.exports = { createUserRoutes };
