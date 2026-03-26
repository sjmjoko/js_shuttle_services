import {
  CognitoUserPool,
  CognitoUser,
  AuthenticationDetails,
  CognitoUserAttribute,
  CognitoUserSession,
} from 'amazon-cognito-identity-js';
import { config } from '../config';
import type { AuthUser } from '../types';

const userPool = new CognitoUserPool({
  UserPoolId: config.cognito.userPoolId,
  ClientId: config.cognito.clientId,
});

export const authService = {
  signUp(email: string, password: string, name: string): Promise<void> {
    return new Promise((resolve, reject) => {
      const attributes = [
        new CognitoUserAttribute({ Name: 'email', Value: email }),
        new CognitoUserAttribute({ Name: 'name', Value: name }),
      ];
      userPool.signUp(email, password, attributes, [], (err) => {
        if (err) return reject(err);
        resolve();
      });
    });
  },

  confirmSignUp(email: string, code: string): Promise<void> {
    return new Promise((resolve, reject) => {
      const user = new CognitoUser({ Username: email, Pool: userPool });
      user.confirmRegistration(code, true, (err) => {
        if (err) return reject(err);
        resolve();
      });
    });
  },

  signIn(email: string, password: string): Promise<AuthUser> {
    return new Promise((resolve, reject) => {
      const user = new CognitoUser({ Username: email, Pool: userPool });
      const authDetails = new AuthenticationDetails({ Username: email, Password: password });

      user.authenticateUser(authDetails, {
        onSuccess: (session: CognitoUserSession) => {
          const idToken = session.getIdToken();
          const token = idToken.getJwtToken();
          const payload = idToken.decodePayload();

          const authUser: AuthUser = {
            email: payload.email || email,
            name: payload.name || '',
            groups: payload['cognito:groups'] || [],
            token,
          };

          localStorage.setItem('ndeya_token', token);
          resolve(authUser);
        },
        onFailure: (err) => reject(err),
      });
    });
  },

  signOut(): void {
    const user = userPool.getCurrentUser();
    if (user) user.signOut();
    localStorage.removeItem('ndeya_token');
  },

  getCurrentUser(): Promise<AuthUser | null> {
    return new Promise((resolve) => {
      const user = userPool.getCurrentUser();
      if (!user) return resolve(null);

      user.getSession((err: Error | null, session: CognitoUserSession | null) => {
        if (err || !session || !session.isValid()) return resolve(null);

        const idToken = session.getIdToken();
        const payload = idToken.decodePayload();

        resolve({
          email: payload.email || '',
          name: payload.name || '',
          groups: payload['cognito:groups'] || [],
          token: idToken.getJwtToken(),
        });
      });
    });
  },

  getToken(): string | null {
    return localStorage.getItem('ndeya_token');
  },
};
