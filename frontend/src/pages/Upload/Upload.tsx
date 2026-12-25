import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import UploadCard from '../../components/UploadCard/UploadCard';
import Masthead from '../../components/Masthead/Masthead';
import styles from './Upload.module.css';

const REDIRECT_DELAY_MS = 1500;

const Upload: React.FC = () => {
  const navigate = useNavigate();
  const [shouldRedirect, setShouldRedirect] = useState(false);

  useEffect(() => {
    if (!shouldRedirect) return;
    const timer = setTimeout(() => navigate('/dashboard'), REDIRECT_DELAY_MS);
    return () => clearTimeout(timer);
  }, [shouldRedirect, navigate]);

  return (
    <div className={styles.uploadPage}>
      <Masthead />
      <div className={styles.container}>
        <h1>Upload de Arquivo CSV</h1>
        <p className={styles.description}>
          Faça upload de um arquivo CSV com dados de sensores para análise de conformidade e predição de risco.
        </p>
        {/* Com leituras descartadas, a página permanece aberta para o aviso ser lido. */}
        <UploadCard onUploadSuccess={({ rows_discarded }) => setShouldRedirect(rows_discarded === 0)} />
      </div>
    </div>
  );
};

export default Upload;
