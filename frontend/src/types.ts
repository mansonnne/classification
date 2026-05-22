export type PossibleValue = {
  идентификатор: number | null;
  минимум_числовой: number | null;
  максимум_числовой: number | null;
  перечислимое_значение: string | null;
};

export type Feature = {
  идентификатор: number;
  название: string;
  тип_признака: "целочисленный" | "перечислимый";
  возможные_значения: PossibleValue[];
};

export type FeatureCreateInput = {
  название: string;
  тип_признака: "целочисленный" | "перечислимый";
};

export type ProbabilityClass = {
  идентификатор: number;
  название: string;
};

export type ProbabilityClassCreateInput = {
  название: string;
};

export type ClassFeatureDescription = {
  класс_вероятности: string;
  признаки: string[];
};

export type ClassFeatureValue = {
  класс_вероятности: string;
  признак: string;
  значения: PossibleValue[];
};

export type PossibleValueCreateInput = {
  признак: string;
  минимум_числовой: number | null;
  максимум_числовой: number | null;
  перечислимое_значение: string | null;
};

export type ClassFeatureDescriptionUpdateInput = {
  класс_вероятности: string;
  признаки: string[];
};

export type ClassFeatureValueUpdateInput = {
  класс_вероятности: string;
  признак: string;
  значения: PossibleValue[];
};

export type KnowledgeBase = {
  классы_вероятности: ProbabilityClass[];
  признаки: Feature[];
  описание_признаков_класса: ClassFeatureDescription[];
  значение_для_класса: ClassFeatureValue[];
};

export type KnowledgeIntegrity = {
  база_знаний_полна: boolean;
  ошибки: string[];
};

export type InstanceValueInput = {
  описание_признаков_экземпляра: string[];
  значение_для_экземпляра: Record<string, string | number>;
};

export type RejectionReason = {
  класс_вероятности: string;
  признак: string;
  значение: string | number;
  сообщение: string;
};

export type RankedCandidate = {
  класс_вероятности: string;
  вероятность: number;
};

export type ClassificationResult = {
  экземпляр_лида: string | null;
  подходящие_классы_вероятности: string[];
  опровергнутые_классы: RejectionReason[];
  объяснение: string[];
  вероятность: number | null;
  ранжированный_список_классов_кандидатов: RankedCandidate[];
};
