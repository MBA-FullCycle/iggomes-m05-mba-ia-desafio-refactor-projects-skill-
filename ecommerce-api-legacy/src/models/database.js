// Conexão, esquema, seed e utilitários de acesso (Promise + transação).
const sqlite3 = require('sqlite3');
const { hashPassword } = require('./password');

const get = (db, sql, params = []) =>
    new Promise((resolve, reject) => db.get(sql, params, (err, row) => (err ? reject(err) : resolve(row))));

const all = (db, sql, params = []) =>
    new Promise((resolve, reject) => db.all(sql, params, (err, rows) => (err ? reject(err) : resolve(rows))));

const run = (db, sql, params = []) =>
    new Promise((resolve, reject) =>
        db.run(sql, params, function onRun(err) {
            return err ? reject(err) : resolve({ lastID: this.lastID, changes: this.changes });
        }));

const SCHEMA = [
    'CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, email TEXT, pass TEXT)',
    'CREATE TABLE IF NOT EXISTS courses (id INTEGER PRIMARY KEY, title TEXT, price REAL, active INTEGER)',
    'CREATE TABLE IF NOT EXISTS enrollments (id INTEGER PRIMARY KEY, user_id INTEGER, course_id INTEGER)',
    'CREATE TABLE IF NOT EXISTS payments (id INTEGER PRIMARY KEY, enrollment_id INTEGER, amount REAL, status TEXT)',
    'CREATE TABLE IF NOT EXISTS audit_logs (id INTEGER PRIMARY KEY, action TEXT, created_at DATETIME)',
];

async function seed(db) {
    const { count } = await get(db, 'SELECT COUNT(*) AS count FROM users');
    if (count > 0) return;
    // Mesmas credenciais de exemplo de antes, agora gravadas com hash (PT-09).
    await run(db, 'INSERT INTO users (name, email, pass) VALUES (?, ?, ?)',
        ['Leonan', 'leonan@fullcycle.com.br', await hashPassword('123')]);
    await run(db, 'INSERT INTO courses (title, price, active) VALUES (?, ?, 1), (?, ?, 1)',
        ['Clean Architecture', 997.0, 'Docker', 497.0]);
    await run(db, 'INSERT INTO enrollments (user_id, course_id) VALUES (1, 1)');
    await run(db, "INSERT INTO payments (enrollment_id, amount, status) VALUES (1, 997.00, 'PAID')");
}

/**
 * Cria a conexão e devolve um objeto com get/all/run e transaction.
 * As transações são enfileiradas porque a conexão SQLite é única: duas
 * requisições simultâneas não podem abrir BEGIN ao mesmo tempo.
 */
async function createDatabase({ dbFile }) {
    const db = new sqlite3.Database(dbFile);
    for (const statement of SCHEMA) await run(db, statement);
    await seed(db);

    let queue = Promise.resolve();
    const transaction = (work) => {
        const execution = queue.then(async () => {
            await run(db, 'BEGIN');
            try {
                const result = await work();
                await run(db, 'COMMIT');
                return result;
            } catch (err) {
                await run(db, 'ROLLBACK');
                throw err;
            }
        });
        queue = execution.catch(() => {});
        return execution;
    };

    return {
        get: (sql, params) => get(db, sql, params),
        all: (sql, params) => all(db, sql, params),
        run: (sql, params) => run(db, sql, params),
        transaction,
        close: () => new Promise((resolve) => db.close(resolve)),
    };
}

module.exports = { createDatabase };
