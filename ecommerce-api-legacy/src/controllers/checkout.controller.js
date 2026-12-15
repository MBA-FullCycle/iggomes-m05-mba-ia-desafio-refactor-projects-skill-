const { ValidationError, UnauthorizedError, NotFoundError } = require('../errors');
const { hashPassword, verifyPassword } = require('../models/password');
const { PAYMENT_STATUS, APPROVED_CARD_PREFIX } = require('../models/payment.model');

const MSG_BAD_REQUEST = 'Bad Request';
const MSG_COURSE_NOT_FOUND = 'Curso não encontrado';
const MSG_PAYMENT_DENIED = 'Pagamento recusado';
const MSG_INVALID_CREDENTIALS = 'Credenciais inválidas';
const MSG_PASSWORD_REQUIRED = 'Senha é obrigatória';
const MSG_SUCCESS = 'Sucesso';

const maskCard = (card) => `****${card.slice(-4)}`;

// Campos JSON do contrato: usr, eml, pwd, c_id, card.
function validateCheckout(body) {
    const { usr: name, eml: email, pwd: password, c_id: courseId, card } = body || {};
    if (!name || !email || !courseId || !card) throw new ValidationError(MSG_BAD_REQUEST);
    if (typeof card !== 'string') throw new ValidationError(MSG_BAD_REQUEST);
    return { name, email, password, courseId, card };
}

const paymentStatusFor = (card) => (card.startsWith(APPROVED_CARD_PREFIX) ? PAYMENT_STATUS.PAID : PAYMENT_STATUS.DENIED);

function createCheckoutController({ db, userModel, courseModel, enrollmentModel, paymentModel, auditLogModel }) {
    // Conta existente: a senha enviada precisa conferir. Conta nova: senha obrigatória, gravada com hash.
    async function resolveBuyer({ name, email, password }) {
        const user = await userModel.findByEmail(email);
        if (user) {
            if (!password || !(await verifyPassword(password, user.pass))) throw new UnauthorizedError(MSG_INVALID_CREDENTIALS);
            return { userId: user.id };
        }
        if (!password) throw new ValidationError(MSG_PASSWORD_REQUIRED);
        return { newUser: { name, email, passwordHash: await hashPassword(password) } };
    }

    return {
        async checkout(body) {
            const input = validateCheckout(body);
            const course = await courseModel.findActiveById(input.courseId);
            if (!course) throw new NotFoundError(MSG_COURSE_NOT_FOUND);

            const buyer = await resolveBuyer(input);

            console.info(`Processando pagamento com cartão ${maskCard(input.card)}`);
            const status = paymentStatusFor(input.card);
            if (status === PAYMENT_STATUS.DENIED) throw new ValidationError(MSG_PAYMENT_DENIED);

            const enrollmentId = await db.transaction(async () => {
                const userId = buyer.userId || (await userModel.create(buyer.newUser));
                const newEnrollmentId = await enrollmentModel.create(userId, input.courseId);
                await paymentModel.create(newEnrollmentId, course.price, status);
                await auditLogModel.record(`Checkout curso ${input.courseId} por ${userId}`);
                return newEnrollmentId;
            });
            return { msg: MSG_SUCCESS, enrollment_id: enrollmentId };
        },
    };
}

module.exports = { createCheckoutController };
