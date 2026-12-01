const express = require('express');
const config = require('./config');
const { notFoundHandler, errorHandler } = require('./errors');
const { createDatabase } = require('./models/database');
const { createUserModel } = require('./models/user.model');
const { createCourseModel } = require('./models/course.model');
const { createEnrollmentModel } = require('./models/enrollment.model');
const { createPaymentModel } = require('./models/payment.model');
const { createAuditLogModel } = require('./models/auditLog.model');
const { createCheckoutController } = require('./controllers/checkout.controller');
const { createReportController } = require('./controllers/report.controller');
const { createUserController } = require('./controllers/user.controller');
const { createCheckoutRoutes } = require('./views/checkout.routes');
const { createReportRoutes } = require('./views/report.routes');
const { createUserRoutes } = require('./views/user.routes');

// Raiz de composição: cria models, controllers e rotas a partir da conexão recebida.
function createApp({ db }) {
    const userModel = createUserModel(db);
    const courseModel = createCourseModel(db);
    const enrollmentModel = createEnrollmentModel(db);
    const paymentModel = createPaymentModel(db);
    const auditLogModel = createAuditLogModel(db);

    const checkoutController = createCheckoutController({
        db, userModel, courseModel, enrollmentModel, paymentModel, auditLogModel,
    });
    const reportController = createReportController({ courseModel });
    const userController = createUserController({ db, userModel, enrollmentModel, paymentModel });

    const app = express();
    app.use(express.json());
    app.use(createCheckoutRoutes(checkoutController));
    app.use(createReportRoutes(reportController));
    app.use(createUserRoutes(userController));
    app.use(notFoundHandler);
    app.use(errorHandler);
    return app;
}

async function start() {
    const db = await createDatabase(config);
    createApp({ db }).listen(config.port, () => {
        console.info(`LMS API rodando na porta ${config.port}`);
    });
}

if (require.main === module) {
    start().catch((err) => {
        console.error('Falha ao iniciar a aplicação:', err.message);
        process.exit(1);
    });
}

module.exports = { createApp };
