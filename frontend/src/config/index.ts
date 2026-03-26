export const config = {
  apiUrl: import.meta.env.VITE_API_URL || '/v1.0',
  cognito: {
    userPoolId: import.meta.env.VITE_COGNITO_USER_POOL_ID || '',
    clientId: import.meta.env.VITE_COGNITO_CLIENT_ID || '',
    region: import.meta.env.VITE_AWS_REGION || 'eu-west-1',
  },
};
