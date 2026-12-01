const { ValidationError, NotFoundError } = require('../errors');
const { hashPassword } = require('../models/user.model');
const { PAYMENT_STATUS } = require('../models/payment.model');

// Regra simulada de aprovação: cartões que começam com este prefixo são aprovados.
const APPROVED_CARD_PREFIX = '4';
const CARD_VISIBLE_DIGITS = 4;
const INVALID_INPUT_MESSAGE = 'Bad Request';

const isFilledString = (value) => typeof value === 'string' && value.length > 0;
const isOptionalString = (value) => value === undefined || value === null || typeof value === 'string';

function parseCourseId(value) {
    if (typeof value !== 'number' && typeof value !== 'string') return null;
    const courseId = Number(value);
    return Number.isInteger(courseId) && courseId > 0 ? courseId : null;
}

// Os nomes dos campos (usr, eml, pwd, c_id, card) fazem parte do contrato HTTP.
function validateCheckoutInput(body) {
    const { usr, eml, pwd, c_id: rawCourseId, card } = body || {};
    if (!usr || !eml || !rawCourseId || !card) throw new ValidationError(INVALID_INPUT_MESSAGE);

    const courseId = parseCourseId(rawCourseId);
    const typesAreValid = isFilledString(usr) && isFilledString(eml) && isFilledString(card) && isOptionalString(pwd);
    if (!typesAreValid || courseId === null) throw new ValidationError(INVALID_INPUT_MESSAGE);

    return { name: usr, email: eml, password: pwd || null, courseId, card };
}

function decidePaymentStatus(card) {
    return card.startsWith(APPROVED_CARD_PREFIX) ? PAYMENT_STATUS.PAID : PAYMENT_STATUS.DENIED;
}

const maskCard = (card) => `****${card.slice(-CARD_VISIBLE_DIGITS)}`;

function createCheckoutController({ db, userModel, courseModel, enrollmentModel, paymentModel, auditLogModel }) {
    async function findOrCreateUser({ name, email, password }) {
        const existingUser = await userModel.findByEmail(email);
        if (existingUser) return existingUser.id;
        if (!password) throw new ValidationError('Senha é obrigatória');
        return userModel.create({ name, email, passwordHash: await hashPassword(password) });
    }

    return {
        async checkout(body) {
            const input = validateCheckoutInput(body);

            const course = await courseModel.findActiveById(input.courseId);
            if (!course) throw new NotFoundError('Curso não encontrado');

            // O pagamento é decidido antes de qualquer gravação: checkout recusado não deixa dados para trás.
            console.info(`Processando pagamento do cartão ${maskCard(input.card)}`);
            const paymentStatus = decidePaymentStatus(input.card);
            if (paymentStatus === PAYMENT_STATUS.DENIED) throw new ValidationError('Pagamento recusado');

            const enrollmentId = await db.transaction(async () => {
                const userId = await findOrCreateUser(input);
                const newEnrollmentId = await enrollmentModel.create({ userId, courseId: course.id });
                await paymentModel.create({ enrollmentId: newEnrollmentId, amount: course.price, status: paymentStatus });
                await auditLogModel.create(`Checkout curso ${course.id} por ${userId}`);
                return newEnrollmentId;
            });

            return { enrollmentId };
        },
    };
}

module.exports = { createCheckoutController };
