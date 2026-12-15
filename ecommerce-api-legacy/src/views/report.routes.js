const express = require('express');
const { asyncHandler } = require('../errors');

function createReportRoutes({ authController, reportController }) {
    const router = express.Router();
    router.get('/api/admin/financial-report', asyncHandler(async (req, res) => {
        authController.requireAdmin(req.get('Authorization'));
        res.json(await reportController.financialReport());
    }));
    return router;
}

module.exports = { createReportRoutes };
