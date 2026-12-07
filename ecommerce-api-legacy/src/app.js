// Raiz de composição: configuração -> banco -> models -> controllers -> views -> erros.
const express = require('express');
const config = require('./config');
const { errorHandler } = require('./errors');
const { createDatabase } = require('./models/database');
const { createUserModel } = require('./models/user.model');
const { createCourseModel } = require('./models/course.model');
const { createEnrollmentModel } = require('./models/enrollment.model');
const { createPaymentModel } = require('./models/payment.model');
const { createAuditLogModel } = require('./models/auditLog.model');
const { createAuthController } = require('./controllers/auth.controller');
const { createCheckoutController } = require('./controllers/checkout.controller');
const { createReportController } = require('./controllers/report.controller');
const { createUserController } = require('./controllers/user.controller');
const { createCheckoutRoutes } = require('./views/checkout.routes');
const { createReportRoutes } = require('./views/report.routes');
const { createUserRoutes } = require('./views/user.routes');

function createApp({ db, settings = config }) {
    const models = {
        userModel: createUserModel(db),
        courseModel: createCourseModel(db),
        enrollmentModel: createEnrollmentModel(db),
        paymentModel: createPaymentModel(db),
        auditLogModel: createAuditLogModel(db),
    };
    const authController = createAuthController({ adminApiKey: settings.adminApiKey });
    const checkoutController = createCheckoutController({ db, ...models });
    const reportController = createReportController(models);
    const userController = createUserController({ db, ...models });

    const app = express();
    app.use(express.json());
    app.use(createCheckoutRoutes({ checkoutController }));
    app.use(createReportRoutes({ authController, reportController }));
    app.use(createUserRoutes({ authController, userController }));
    app.use(errorHandler); // sempre por último
    return app;
}

if (require.main === module) {
    createDatabase(config)
        .then((db) => {
            createApp({ db }).listen(config.port, () => {
                console.info(`Frankenstein LMS rodando na porta ${config.port}...`);
            });
        })
        .catch((err) => {
            console.error(`Falha ao iniciar: ${err.message}`);
            process.exit(1);
        });
}

module.exports = { createApp };
