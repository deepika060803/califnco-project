import { initializeApp } from "firebase/app";
import { getFirestore } from "firebase/firestore";

const firebaseConfig = {
  apiKey: "AIzaSyBpwyEZRwq28t1n2-W5YU9qmYTQlv-MBDQ",
  authDomain: "califnco-project-cccd2.firebaseapp.com",
  projectId: "califnco-project-cccd2",
  storageBucket: "califnco-project-cccd2.firebasestorage.app",
  messagingSenderId: "489183857387",
  appId: "1:489183857387:web:91e8530703d171a1798cae",
};

const app = initializeApp(firebaseConfig);
export const db = getFirestore(app);