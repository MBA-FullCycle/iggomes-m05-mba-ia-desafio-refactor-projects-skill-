const crypto = require('crypto');
const { promisify } = require('util');

const scrypt = promisify(crypto.scrypt);
const SALT_BYTES = 16;
const HASH_KEY_LENGTH = 64;

// Hash lento com salt aleatório por usuário. Formato gravado: "<salt>:<hash>" em hex.
async function hashPassword(password) {
    const salt = crypto.randomBytes(SALT_BYTES).toString('hex');
    const derivedKey = await scrypt(password, salt, HASH_KEY_LENGTH);
    return `${salt}:${derivedKey.toString('hex')}`;
}

function createUserModel(db) {
    return {
        findByEmail(email) {
            return db.get('SELECT id FROM users WHERE email = ?', [email]);
        },

        async create({ name, email, passwordHash }) {
            const { lastID } = await db.run('INSERT INTO users (name, email, pass) VALUES (?, ?, ?)', [
                name,
                email,
                passwordHash,
            ]);
            return lastID;
        },

        deleteById(id) {
            return db.run('DELETE FROM users WHERE id = ?', [id]);
        },
    };
}

module.exports = { createUserModel, hashPassword };
